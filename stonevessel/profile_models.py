"""Can the body outline be drawn in ONE pass by a simple mechanism, or is it a
compound of pieces joined together?

Candidate generators (all buildable without electronics):
  arc        - a pivoted arm of fixed length (compass / swing-arm guide)
  ellipse    - trammel of Archimedes or a string-and-two-pins (axes free to tilt)
  conic      - any conic (ellipse/parabola/hyperbola: string, trammel, or a
               straight-edge cutting a cone-shaped template)
  k-arc G1   - k arcs joined tangentially (k swing-arm set-ups, or a template
               built from k arcs): the "compound shape" hypothesis

Each fit reports geometric RMS / max distance from the scan outline. Compare
with the scan noise floor; a model that reaches the noise floor is "enough".
"""
import numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree

from .sections import fit_circle


def _dist(curve, pts):
    d, _ = cKDTree(curve).query(pts)
    return d


def _stats(name, d, n_params, extra=None):
    out = dict(model=name, rms_um=float(np.sqrt(np.mean(d ** 2)) * 1000), max_um=float(d.max() * 1000),
               params=n_params)
    out.update(extra or {})
    return out


def fit_arc(pts):
    cx, cy, R, _ = fit_circle(pts)
    d = np.abs(np.hypot(pts[:, 0] - cx, pts[:, 1] - cy) - R)
    return _stats("arc", d, 3, dict(radius=float(R), centre=[float(cx), float(cy)]))


def _ellipse_points(p, n=4000, t0=-np.pi, t1=np.pi):
    cx, cy, a, b, th = p
    t = np.linspace(t0, t1, n)
    c, s = np.cos(th), np.sin(th)
    x, y = a * np.cos(t), b * np.sin(t)
    return np.c_[cx + c * x - s * y, cy + s * x + c * y]


def fit_ellipse(pts):
    # seed from the best arc
    cx, cy, R, _ = fit_circle(pts)
    best = None
    for th0 in np.linspace(0, np.pi, 6, endpoint=False):
        def res(p):
            cx, cy, a, b, th = p
            c, s = np.cos(th), np.sin(th)
            X, Y = pts[:, 0] - cx, pts[:, 1] - cy
            u, v = c * X + s * Y, -s * X + c * Y
            # approximate geometric distance: radial scaling error
            r = np.hypot(u / a, v / b)
            return (r - 1) * np.hypot(u, v) / np.maximum(r, 1e-9)
        try:
            sol = least_squares(res, [cx, cy, R, R * 0.9, th0], x_scale="jac", max_nfev=4000)
        except Exception:
            continue
        if best is None or sol.cost < best.cost:
            best = sol
    cx, cy, a, b, th = best.x
    d = _dist(_ellipse_points(best.x, 20000), pts)
    a, b = abs(a), abs(b)
    return _stats("ellipse (trammel / string)", d, 5,
                  dict(semi_axes=[float(max(a, b)), float(min(a, b))], centre=[float(cx), float(cy)],
                       tilt_deg=float(np.degrees(th) % 180)))


def fit_conic(pts):
    """General conic, algebraic fit then geometric distance via dense sampling."""
    m = pts.mean(0); sc = pts.std()
    P = (pts - m) / sc
    x, y = P[:, 0], P[:, 1]
    D = np.c_[x * x, x * y, y * y, x, y, np.ones_like(x)]
    _, _, Vt = np.linalg.svd(D, full_matrices=False)
    A, B, C, Dd, E, F = Vt[-1]
    # sample the conic over the data bbox on a fine grid via marching on y
    g = np.linspace(P[:, 1].min() - 0.05, P[:, 1].max() + 0.05, 20000)
    xs = []
    for yy in g:
        roots = np.roots([A, B * yy + Dd, C * yy * yy + E * yy + F]) if abs(A) > 1e-12 else \
            np.array([-(C * yy * yy + E * yy + F) / (B * yy + Dd)])
        roots = roots[np.isreal(roots)].real
        for r in roots:
            xs.append((r, yy))
    curve = np.array(xs) * sc + m
    d = _dist(curve, pts)
    disc = B * B - 4 * A * C
    kind = "ellipse" if disc < -1e-9 else ("hyperbola" if disc > 1e-9 else "parabola")
    return _stats(f"conic ({kind})", d, 5)


def arc_chain(p0, ang0, kappas, lengths, n_per=2000):
    """Tangent-continuous chain of arcs: start point, start heading, per-arc curvature & length."""
    pts = [np.asarray(p0, float)]
    ang = ang0
    for k, L in zip(kappas, lengths):
        s = np.linspace(0, L, n_per)[1:]
        if abs(k) < 1e-12:
            seg = pts[-1] + np.c_[s * np.cos(ang), s * np.sin(ang)]
        else:
            seg = pts[-1] + np.c_[(np.sin(ang + k * s) - np.sin(ang)) / k, -(np.cos(ang + k * s) - np.cos(ang)) / k]
        pts.extend(seg)
        ang = ang + k * L
    return np.array(pts)


def fit_arc_chain(pts, k, init=None):
    """k tangent arcs; pts must be ordered along the outline.

    `init` = (p0, ang0, kappas, lengths) from a (k-1)-arc fit: the longest arc is
    split in two, so adding an arc never makes the fit worse.
    """
    seglen = np.r_[0, np.cumsum(np.linalg.norm(np.diff(pts, axis=0), axis=1))]
    Ltot = seglen[-1]
    d0 = pts[min(5, len(pts) - 1)] - pts[0]
    ang0 = np.arctan2(d0[1], d0[0])
    kap0 = 1 / fit_circle(pts)[2]
    # sign of the curvature: which side the outline bends to
    v1, v2 = pts[len(pts) // 2] - pts[0], pts[-1] - pts[len(pts) // 2]
    sgn = np.sign(v1[0] * v2[1] - v1[1] * v2[0]) or 1
    x0 = np.r_[pts[0], ang0, np.full(k, sgn * kap0), np.full(k, Ltot / k)]
    if init is not None:
        p0, a0, ks, ls = init
        i = int(np.argmax(ls))
        ks = np.r_[ks[:i], ks[i], ks[i], ks[i + 1:]]
        ls = np.r_[ls[:i], ls[i] / 2, ls[i] / 2, ls[i + 1:]]
        x0 = np.r_[p0, a0, ks, ls]

    def res(x):
        c = arc_chain(x[:2], x[2], x[3:3 + k], np.abs(x[3 + k:]), 400)
        tree = cKDTree(c)
        d, _ = tree.query(pts)
        # keep total length close to the data so ends are not left dangling
        return np.r_[d, 0.1 * (np.abs(x[3 + k:]).sum() - Ltot)]

    sol = least_squares(res, x0, x_scale="jac", max_nfev=300 * (k + 2), diff_step=1e-6)
    x = sol.x
    curve = arc_chain(x[:2], x[2], x[3:3 + k], np.abs(x[3 + k:]), 3000)
    d = _dist(curve, pts)
    state = (x[:2], x[2], x[3:3 + k], np.abs(x[3 + k:]))
    radii = [float(1 / abs(v)) if abs(v) > 1e-12 else float("inf") for v in x[3:3 + k]]
    return _stats(f"{k}-arc tangent chain", d, 3 + 2 * k,
                  dict(radii=radii, lengths=[float(v) for v in np.abs(x[3 + k:])])), curve, state


def blend_depth(delta_kappa, width):
    """Material that must be removed/added to hide a curvature step.

    Two arcs meeting tangentially with curvature jump `delta_kappa` (1/mm); a
    polished blend spreads the jump linearly over `width` (mm). Returns the
    maximum normal deviation between blended and unblended curves (mm).
    Integrates e'' = ramp - step twice (small-slope approximation).
    """
    s = np.linspace(-width, width, 4001)
    ds = s[1] - s[0]
    step = np.where(s >= 0, delta_kappa, 0.0)
    ramp = np.clip((s + width / 2) / width, 0, 1) * delta_kappa
    e2 = ramp - step
    e1 = np.cumsum(e2) * ds
    e = np.cumsum(e1) * ds
    return float(np.abs(e - e[0]).max())


def compare_models(pts, max_arcs=4):
    out = [fit_arc(pts), fit_ellipse(pts), fit_conic(pts)]
    curves = {}
    state = None
    for k in range(1, max_arcs + 1):
        st, c, state = fit_arc_chain(pts, k, state)
        if k > 1:
            out.append(st); curves[k] = c
    return out, curves


def noise_floor(pts, smooth=2.0):
    """RMS of the outline about a Gaussian-smoothed copy (scan noise + fine texture), mm."""
    from .meridian import resample
    Q, s = resample(pts, 0.05)
    sig = smooth / 0.05
    k = np.arange(-int(4 * sig), int(4 * sig) + 1)
    g = np.exp(-0.5 * (k / sig) ** 2); g /= g.sum()
    pad = len(k) // 2
    Qp = np.pad(Q, ((pad, pad), (0, 0)), mode="reflect", reflect_type="odd")
    S = np.c_[np.convolve(Qp[:, 0], g, "valid"), np.convolve(Qp[:, 1], g, "valid")]
    return float(np.sqrt(np.mean(np.sum((Q - S)[pad:-pad] ** 2, axis=1))))
