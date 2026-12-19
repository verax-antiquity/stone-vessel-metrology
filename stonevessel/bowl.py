"""Out-of-round set-up for wide, squat bowls (UC15581, UC15585).

Differences from template.profiles():
- body range: every height where >= 80% of the meridians have an outer surface, minus 3 mm at each end
  (the jar 'calm curvature' rule keeps only a sliver of a bowl);
- axis from the shortest principal axis (find_axis tilted these bowls ~20 deg), then centre-line refinement
  with the lugs properly excluded;
- two opposite lugs: only one is detected, so the opposite one is added to the excluded angles;
- a second capture of the same object can be registered onto the first (ICP), so both share one axis and
  one rotation frame; this replaces a failed independent axis fit and removes the half-turn ambiguity.
CLI: python -m stonevessel.bowl REF.stl OUT_REF.json [OTHER.stl OUT_OTHER.json]
"""
import json, sys
import numpy as np, trimesh
from .axis import find_axis, align_to_axis
from .profile_study import handle_angles
from .batch import guess_scale
from .template import _sample, _centre_line, DZ

def load(path):
    m = trimesh.load(path, force="mesh"); m.apply_scale(guess_scale(m)); return m

def bowl_profiles(m, n_mer=120, refine=2, hd=None):
    hd = handle_angles(m) if hd is None else hd
    angles = [p for p in np.arange(0, 360, 360 / n_mer)
              if all(abs(((p - h + 180) % 360) - 180) >= 25 for h in hd)]
    def sample():
        z0, z1 = m.bounds[:, 2]; zs = np.arange(z0 + 0.5, z1 - 0.5, DZ)
        from .meridian import outer_profile
        R = np.array([outer_profile(m, np.radians(p), zs) for p in angles])
        ok = np.isfinite(R).mean(0) >= 0.8
        idx = np.where(ok)[0]
        if len(idx) == 0: return zs[:0], np.zeros((0, 0)), np.array([])
        # longest run of good heights, minus 3 mm each end
        runs = np.split(idx, np.where(np.diff(idx) > 1)[0] + 1); r = max(runs, key=len)
        zs = zs[r[0]:r[-1] + 1]; zs = zs[(zs > zs[0] + 3) & (zs < zs[-1] - 3)]
        return (zs, *_sample(m, angles, zs))
    zs, P, ang = sample()
    for _ in range(refine):
        if len(P) < 6: break
        cx, cy = _centre_line(zs, P, ang)
        d = np.array([cx[1], cy[1], 1.0]); d /= np.linalg.norm(d)
        m.apply_translation([-cx[0], -cy[0], 0]); m.apply_transform(trimesh.geometry.align_vectors(d, [0, 0, 1]))
        zs, P, ang = sample()
    return zs, P, ang, m

def tilt_search(m, hd, span=12.0, steps=(3.0, 1.0, 0.33)):
    """Choose the axis tilt that makes the lug-free slices roundest: grid over two tilt angles, each slice
    fitted with its own circle; score = rms of what is left. Needed because the lugs pull every
    centre-based axis fit off line on these bowls."""
    from .meridian import outer_profile
    angs = [p for p in np.arange(0, 360, 10.0) if all(abs(((p - h + 180) % 360) - 180) >= 25 for h in hd)]
    a = np.radians(angs); B = np.c_[np.ones_like(a), np.cos(a), np.sin(a)]
    def score(tx, ty):
        mm = m.copy(); c = mm.bounds.mean(0)
        R = trimesh.transformations.euler_matrix(np.radians(tx), np.radians(ty), 0)
        mm.apply_translation(-c); mm.apply_transform(R)
        z0, z1 = mm.bounds[:, 2]; zs = np.linspace(z0 + 0.3 * (z1 - z0), z0 + 0.7 * (z1 - z0), 15)
        P = np.array([outer_profile(mm, t, zs) for t in a])
        ok = np.isfinite(P).all(0)
        if ok.sum() < 8: return np.inf
        P = P[:, ok]; E = P - B @ np.linalg.lstsq(B, P, rcond=None)[0]
        return float(np.sqrt(np.mean(E ** 2)))
    best = (score(0, 0), 0.0, 0.0); cx, cy = 0.0, 0.0
    for st in steps:
        for tx in np.arange(cx - span, cx + span + 1e-9, st):
            for ty in np.arange(cy - span, cy + span + 1e-9, st):
                sc = score(tx, ty)
                if sc < best[0]: best = (sc, tx, ty)
        cx, cy = best[1], best[2]; span = 2 * st
    c = m.bounds.mean(0); m.apply_translation(-c)
    m.apply_transform(trimesh.transformations.euler_matrix(np.radians(cx), np.radians(cy), 0))
    m.apply_translation([0, 0, -m.bounds[0, 2]])
    return best

def register(moving, fixed, n=6000, seed=0):
    """ICP of moving onto fixed, trying the 24 axis-flip/rotation starts after centring; lowest cost wins."""
    rng = np.random.default_rng(seed)
    pm = moving.sample(n, seed=seed) if hasattr(moving, 'sample') else None
    pm = trimesh.sample.sample_surface(moving, n, seed=seed)[0]; pf = trimesh.sample.sample_surface(fixed, 3 * n, seed=seed)[0]
    cm, cf = pm.mean(0), pf.mean(0)
    # principal frames for a first guess
    def frame(p): w, v = np.linalg.eigh(np.cov((p - p.mean(0)).T)); return v
    Fm, Ff = frame(pm), frame(pf); best = None
    for sx in (1, -1):
        for sy in (1, -1):
            for perm in ([0, 1, 2], [1, 0, 2], [0, 2, 1], [2, 1, 0], [1, 2, 0], [2, 0, 1]):
                A = Fm[:, perm] * np.array([sx, sy, 1.0]); 
                if np.linalg.det(A) * np.linalg.det(Ff) < 0: A[:, 2] *= -1
                Rm = Ff @ A.T
                T0 = np.eye(4); T0[:3, :3] = Rm; T0[:3, 3] = cf - Rm @ cm
                for th in np.radians(np.arange(0, 360, 45)):   # spin about the fixed frame's long-symmetry axis (z)
                    Rz = trimesh.transformations.rotation_matrix(th, [0, 0, 1], cf)
                    T, _, cost = trimesh.registration.icp(pm, pf, initial=Rz @ T0, threshold=1e-6, max_iterations=40)
                    if best is None or cost < best[0]: best = (cost, T)
    return best

def refine_icp(moving, fixed, n=20000, rounds=30, seed=1):
    """Trimmed point-to-surface ICP: each round keeps pairs closer than 2.5x the median distance
    (drops surface seen by only one capture), then a rigid Procrustes fit. Returns 4x4 and median distance."""
    p0 = trimesh.sample.sample_surface(moving, n, seed=seed)[0]; T = np.eye(4)
    for _ in range(rounds):
        p = trimesh.transform_points(p0, T); q, d, _ = trimesh.proximity.closest_point(fixed, p)
        k = d < 2.5 * np.median(d)
        M, _, _ = trimesh.registration.procrustes(p[k], q[k], reflection=False, scale=False, return_cost=True)
        T = M @ T
    p = trimesh.transform_points(p0, T); _, d, _ = trimesh.proximity.closest_point(fixed, p)
    return T, float(np.median(d))

def dump(out, zs, P, ang):
    json.dump(dict(z=zs.tolist(), P=np.where(np.isnan(P), None, P).tolist(), ang=ang.tolist()), open(out, 'w'))

if __name__ == "__main__":
    ref = load(sys.argv[1])
    # find_axis tilts these squat lugged bowls by about 20 deg (centre wanders 1-10 mm over the height);
    # the shortest principal axis of the surface points is the bowl axis (checked on side and top views)
    v = np.asarray(ref.vertices); w, V = np.linalg.eigh(np.cov((v - v.mean(0)).T))
    ref = align_to_axis(ref, v.mean(0), V[:, 0])
    hd = handle_angles(ref)
    # these bowls have two opposite pierced lugs; handle_angles finds only one side (two peaks about 20 deg
    # apart), so exclude the matching opposite lug as well
    h0 = np.degrees(np.angle(np.mean(np.exp(1j * np.radians(hd))))) % 360
    hd = [h0, (h0 + 180) % 360]
    sc, tx, ty = tilt_search(ref, hd)
    print('tilt search: rms %.0f um at tilt %.2f, %.2f deg' % (sc * 1e3, tx, ty), flush=True)
    zs, P, ang, ref = bowl_profiles(ref, hd=hd, refine=int(__import__('os').environ.get('BOWL_REFINE', '2'))); dump(sys.argv[2], zs, P, ang)
    print(sys.argv[1], 'heights', round(zs[0], 1), round(zs[-1], 1), 'meridians', len(ang), 'handles', np.round(hd), flush=True)
    if len(sys.argv) > 3:
        oth = load(sys.argv[3]); cost, T = register(oth, ref); oth.apply_transform(T)
        T2, med = refine_icp(oth, ref); oth.apply_transform(T2)
        print('  registration: median surface distance %.3f mm' % med, flush=True)
        zs2, P2, ang2, _ = bowl_profiles(oth, refine=0, hd=hd); dump(sys.argv[4], zs2, P2, ang2)
        print(sys.argv[3], 'heights', round(zs2[0], 1), round(zs2[-1], 1), 'meridians', len(ang2), flush=True)
