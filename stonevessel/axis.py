"""Find the rotational axis of a vessel.

Start from the principal axis of inertia whose two partner moments are most
nearly equal (the symmetry axis), then refine: fit a circle to many horizontal
slices and fit a line through the circle centres, repeat.
"""
import numpy as np
import trimesh

from .sections import slice_points, fit_circle_robust, fit_circle


def _initial_axis(mesh):
    vals, vecs = trimesh.inertia.principal_axis(mesh.moment_inertia if mesh.is_watertight
                                                 else np.cov(mesh.vertices.T))
    best, score = 0, np.inf
    for i in range(3):
        a, b = [vals[j] for j in range(3) if j != i]
        s = abs(a - b) / max(abs(a) + abs(b), 1e-12)
        if s < score:
            best, score = i, s
    return vecs[best]


def _rotation_to_z(axis):
    axis = axis / np.linalg.norm(axis)
    return trimesh.geometry.align_vectors(axis, [0, 0, 1])


def align_transform(mesh, origin, axis):
    """4x4 transform putting `axis` along +Z through the origin, base at z=0."""
    T = np.eye(4); T[:3, 3] = -np.asarray(origin, float)
    T = _rotation_to_z(axis) @ T
    zmin = trimesh.transform_points(mesh.vertices, T)[:, 2].min()
    S = np.eye(4); S[2, 3] = -zmin
    return S @ T


def align_to_axis(mesh, origin, axis):
    m = mesh.copy()
    m.apply_transform(align_transform(mesh, origin, axis))
    return m


def _candidates(mesh):
    cov = np.cov(mesh.vertices.T)
    _, vecs = np.linalg.eigh(cov)
    c = [vecs[:, i] for i in range(3)] + [np.array([0, 0, 1.0]), np.array([0, 1.0, 0]), np.array([1.0, 0, 0])]
    out = []
    for v in c:
        if all(abs(np.dot(v, u)) < 0.995 for u in out):
            out.append(v)
    return out


def roundness_score(mesh, origin, axis, n_slices=25, trim=0.15):
    """Median circle-fit RMS / radius over slices: lower = better symmetry axis."""
    m = mesh.copy(); m.apply_transform(align_transform(mesh, origin, axis))
    zmax = m.bounds[1, 2]
    sc = []
    for z in np.linspace(trim * zmax, (1 - trim) * zmax, n_slices):
        pts = slice_points(m, z)
        if pts is None or len(pts) < 20:
            continue
        cx, cy, r, res = fit_circle_robust(pts)
        sc.append(res / r)
    return float(np.median(sc)) if len(sc) >= 5 else np.inf


def find_axis(mesh, iterations=4, n_slices=40, trim=0.08):
    """Return (origin, unit axis) of best rotational symmetry, in the mesh frame.

    Every principal axis and the scan's own X/Y/Z are tried as starting points;
    each is refined, and the one giving the roundest slices wins.
    """
    best = None
    for start in _candidates(mesh):
        o, a = mesh.centroid, start
        sc = sc0 = roundness_score(mesh, o, a)
        for _ in range(iterations):
            # the centre-line refinement fixes tilt, which the roundness score
            # barely sees; only reject it if it clearly makes slices worse
            o2, a2 = _refine(mesh, o, a, 1, n_slices, trim)
            sc2 = roundness_score(mesh, o2, a2)
            if not sc2 < 1.2 * sc0:
                break
            o, a, sc = o2, a2, sc2
        if best is None or sc < best[0]:
            best = (sc, o, a)
    _, o, a = best
    # re-centre the origin on the median robust slice centre (direction kept)
    T = align_transform(mesh, o, a)
    m = mesh.copy(); m.apply_transform(T)
    zmax = m.bounds[1, 2]
    cs = []
    for z in np.linspace(trim * zmax, (1 - trim) * zmax, n_slices):
        pts = slice_points(m, z)
        if pts is not None and len(pts) >= 20:
            cs.append(fit_circle_robust(pts)[:2])
    if cs:
        cx, cy = np.median(np.array(cs), axis=0)
        o = trimesh.transform_points([[cx, cy, 0.0]], np.linalg.inv(T))[0]
    return o, a


def _refine(mesh, origin, axis, iterations, n_slices, trim):
    for _ in range(iterations):
        T = align_transform(mesh, origin, axis)
        m = mesh.copy(); m.apply_transform(T)
        zmax = m.bounds[1, 2]
        c = []
        for z in np.linspace(trim * zmax, (1 - trim) * zmax, n_slices):
            pts = slice_points(m, z)
            if pts is None or len(pts) < 20:
                continue
            cx, cy, r, res = fit_circle_robust(pts)
            c.append((cx, cy, z))
        c = np.array(c)
        if len(c) < 5:
            break
        A = np.c_[c[:, 2], np.ones(len(c))]
        (ax, bx), *_ = np.linalg.lstsq(A, c[:, 0], rcond=None)
        (ay, by), *_ = np.linalg.lstsq(A, c[:, 1], rcond=None)
        d = np.array([ax, ay, 1.0]); d /= np.linalg.norm(d)
        Ti = np.linalg.inv(T)
        origin = trimesh.transform_points([[bx, by, 0.0]], Ti)[0]
        axis = Ti[:3, :3] @ d
    return origin, axis / np.linalg.norm(axis)
