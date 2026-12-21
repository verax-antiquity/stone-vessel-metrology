"""Can the WHOLE outer outline (foot to rim top) be drawn by a settings machine instead of a template?
Model: a chain of K tangent-joined arcs (linked radius bars; a straight piece = a bar of infinite length).
Settings = start point and direction (3) + per arc a radius and a length (2K).
Fit: curvature along the outline is split into K constant pieces (optimal segmentation), then all settings are
refined by least squares on the distance to the outline. Reported: rms and worst distance, by region.
Also: is any part of the outline straight (a sanded facet would leave flat runs)? Share of length with
radius of curvature above 500 mm."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, sys, numpy as np
sys.path.insert(0, _A + '/analog')
from profile_fits import arc_chain
from scipy.ndimage import gaussian_filter1d
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
name = sys.argv[1]; A = json.load(open(f'{_A}/wholeprofile/analyse_{name}.json'))
P = np.asarray(A['ref']); h = 0.2
s = np.r_[0, np.cumsum(np.hypot(*np.diff(P, axis=0).T))]
x, y = gaussian_filter1d(P[:, 0], 0.5 / h), gaussian_filter1d(P[:, 1], 0.5 / h)
dx, dy = np.gradient(x, s), np.gradient(y, s); th = np.unwrap(np.arctan2(dy, dx)); k = np.gradient(th, s)
print(f"{name}: outline length {s[-1]:.1f} mm, {len(P)} points")
flat = np.abs(k) < 1 / 500; print(f"Share of the outline that is straight (radius > 500 mm): {flat.mean():.0%}")

def segment(k, K, minlen=3):
    n = len(k); c1 = np.r_[0, np.cumsum(k)]; c2 = np.r_[0, np.cumsum(k * k)]
    cost = lambda i, j: (c2[j] - c2[i]) - (c1[j] - c1[i])**2 / (j - i)
    D = np.full((K + 1, n + 1), np.inf); D[0, 0] = 0; B = np.zeros((K + 1, n + 1), int)
    for q in range(1, K + 1):
        for j in range(q * minlen, n + 1):
            best, bi = np.inf, 0
            for i in range((q - 1) * minlen, j - minlen + 1):
                v = D[q - 1, i] + cost(i, j)
                if v < best: best, bi = v, i
            D[q, j], B[q, j] = best, bi
    cuts = [n]
    for q in range(K, 0, -1): cuts.append(B[q, cuts[-1]])
    return cuts[::-1]

dense = lambda Q: np.vstack([np.linspace(Q[i], Q[i+1], 11)[:-1] for i in range(len(Q)-1)])
REG = dict(rim=(-8, 0.5), neck=(-30, -8), body=(-110, -30), foot=(-121.5, -110))
def circ(Q):
    A_ = np.c_[2 * Q, np.ones(len(Q))]; c = np.linalg.lstsq(A_, (Q**2).sum(1), rcond=None)[0]
    R = np.sqrt(max(c[2] + c[0]**2 + c[1]**2, 1e-9)); d = np.hypot(*(Q - c[:2]).T) - R
    if R > 2000: # treat as straight
        u, sv, vt = np.linalg.svd(Q - Q.mean(0)); d = (Q - Q.mean(0)) @ vt[1]
    return R, d

# segmentation on geometry: cost of a piece = squared distance of its points to their best circle
step = 3; Ps = P[::step]; n = len(Ps); minpts = 3
C = np.full((n + 1, n + 1), np.inf)
for i in range(n):
    for j in range(i + minpts, n + 1):
        C[i, j] = np.sum(circ(Ps[i:j])[1]**2)
def seg_geo(K):
    D = np.full((K + 1, n + 1), np.inf); D[0, 0] = 0; B = np.zeros((K + 1, n + 1), int)
    for q in range(1, K + 1):
        for j in range(q * minpts, n + 1):
            v = D[q - 1, :j] + C[:j, j]; i = int(np.argmin(v)); D[q, j], B[q, j] = v[i], i
    cuts = [n]
    for q in range(K, 0, -1): cuts.append(B[q, cuts[-1]])
    return [min(c * step, len(P)) for c in cuts[::-1]]

x, y = gaussian_filter1d(P[:, 0], 0.3 / h), gaussian_filter1d(P[:, 1], 0.3 / h)
dx, dy = np.gradient(x, s), np.gradient(y, s); th = np.unwrap(np.arctan2(dy, dx))
def circfull(Q):
    A_ = np.c_[2 * Q, np.ones(len(Q))]; c = np.linalg.lstsq(A_, (Q**2).sum(1), rcond=None)[0]
    return c[:2], np.sqrt(max(c[2] + c[0]**2 + c[1]**2, 1e-9))
rows = []
for K in (4, 6, 8, 10, 12, 14, 16, 20):
    cuts = seg_geo(K); cuts[-1] = len(P)
    fits = [circfull(P[a:b]) for a, b in zip(cuts[:-1], cuts[1:])]
    dind = np.concatenate([np.abs(circ(P[a:b])[1]) for a, b in zip(cuts[:-1], cuts[1:])]) * 1e3
    regi = {n_: float(np.sqrt(np.mean(dind[(P[:, 1] > a) & (P[:, 1] < b)]**2))) for n_, (a, b) in REG.items()}
    # joints: do neighbouring arcs meet, and smoothly?  gap between the two circles at the joint point, and kink angle
    gaps, kinks = [], []
    for j in range(1, K):
        q = P[cuts[j]]; (c1, R1), (c2, R2) = fits[j - 1], fits[j]
        p1 = c1 + (q - c1) / np.linalg.norm(q - c1) * R1; p2 = c2 + (q - c2) / np.linalg.norm(q - c2) * R2
        gaps.append(np.linalg.norm(p1 - p2) * 1e3)
        t1 = np.arctan2(*(p1 - c1)[::-1]); t2 = np.arctan2(*(p2 - c2)[::-1])
        kk_ = np.degrees(abs((t1 - t2 + np.pi) % (2*np.pi) - np.pi)); kinks.append(min(kk_, 180 - kk_))   # an S-bend flips the normal
    rows.append(dict(K=K, settings=3 * K, rms=float(np.sqrt(np.mean(dind**2))), reg=regi,
                     arcs=[dict(R=float(R), centre=[float(c[0]), float(c[1])], z=[float(P[a,1]), float(P[min(b,len(P))-1,1])])
                           for (c, R), a, b in zip(fits, cuts[:-1], cuts[1:])],
                     joint_gap_um=[float(g) for g in gaps], joint_kink_deg=[float(k_) for k_ in kinks]))
    print(f"K={K:2d} arcs ({3*K:2d} settings): rms {rows[-1]['rms']:5.1f} um  (rim {regi['rim']:.0f}, neck {regi['neck']:.0f}, body {regi['body']:.0f}, foot {regi['foot']:.0f})"
          f" | joints: gap median {np.median(gaps):4.0f} um, kink median {np.median(kinks):4.1f} deg, max {max(kinks):4.1f}", flush=True)
json.dump(rows, open(f'{_A}/wholeprofile/settings_fit_{name}.json', 'w'), indent=1)
best = next(r for r in rows if r['rms'] < 15)
print(f"\nSettings for {best['K']} arcs (from the foot to the rim): radius, pivot (r, z), height range, mm")
for q in best['arcs']:
    print(f"   R {q['R']:8.2f}   pivot ({q['centre'][0]:8.2f}, {q['centre'][1]:8.2f})   z {q['z'][0]:7.1f} to {q['z'][1]:7.1f}")
