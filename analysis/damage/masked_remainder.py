"""Fine-bump depth and repeat-scan match with damage (chips + bumps from damage.py) left out.
Remainder = oval removed, 5 mm high-pass in z (as before); damaged cells and a 1-cell margin are excluded
from the high-pass (normalised filtering) and from every statistic."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK, ANALYSIS
import numpy as np, sys
sys.path.insert(0, ANALYSIS + '/damage'); sys.path.insert(0, ANALYSIS + '/oor')
sys.path.insert(0, WORK)
import io, contextlib
with contextlib.redirect_stdout(io.StringIO()):
    from damage import damage
    from remainder_unbiased_pairs import dzfit
    from mirror import grid
from scipy.ndimage import gaussian_filter1d
DZ = 0.25
def rem(n, use_mask=True):
    z, a, P, E, s, D = damage(n); bad = (D['chips'] | D['bumps']) if use_mask else np.zeros_like(D['chips'])
    Q = P.copy(); Q[bad] = np.nan
    M = np.c_[np.ones_like(a), np.cos(a), np.sin(a), np.cos(2*a), np.sin(2*a)]
    R = np.full_like(Q, np.nan)
    for j in range(Q.shape[1]):
        ok = np.isfinite(Q[:, j])
        if ok.sum() > 12: R[ok, j] = Q[ok, j] - M[ok] @ np.linalg.lstsq(M[ok], Q[ok, j], rcond=None)[0]
    F = np.where(np.isfinite(R), R, 0); W = gaussian_filter1d(np.isfinite(R).astype(float), 5/DZ, axis=1)
    return z, a, R - gaussian_filter1d(F, 5/DZ, axis=1) / np.maximum(W, 1e-6)
pairs = [('UC14996-hi-pub', 'UC14996-lo-pub', 0), ('UC15603-hi-pub', 'UC15603-lo-pub', 0), ('UC15604-hi-pub', 'UC15604-lo-pub', 0),
         ('UC15606-hi-pub', 'UC15606-lo-pub', 0), ('UC5408A-hi-pub', 'UC5408A-lo-pub', 0), ('UC4354-hi-pub', 'UC4354-lo-pub', 0),
         ('UC15626-hi-pub', 'UC15626-lo-pubF', 186), ('UC15607-hi-30deg-pub', 'UC15607-lo-30deg-pub', 180),
         ('UC4356-hi-pub', 'UC4356-lo-30deg-pub', 180), ('Vase-5', 'vase-5-WM', 0)]
print("pair      | bump rms um A/B unmasked -> masked | p-v 90% um masked | match true angle unmasked -> masked | wrong angles mean sd (masked) | z")
for A, B, rot in pairs:
    dz = dzfit(A, B); out = []
    for mk in (False, True):
        za, aa, Ra = rem(A, mk); zb, ab, Rb = rem(B, mk); zb = zb + dz
        g = np.arange(max(za.min(), zb.min()), min(za.max(), zb.max()), 0.25)
        X = np.array([np.interp(g, za, r, left=np.nan, right=np.nan) for r in grid(aa, Ra)])
        def match(o):
            Y = np.array([np.interp(g, zb, r, left=np.nan, right=np.nan) for r in grid(ab + np.radians(o), Rb)]); ok = np.isfinite(X) & np.isfinite(Y)
            x, y = X[ok]-X[ok].mean(), Y[ok]-Y[ok].mean(); return x@y/np.sqrt((x@x)*(y@y))
        w = np.array([match(rot + o) for o in list(range(30, 151, 6)) + list(range(210, 331, 6))])
        out.append((np.sqrt(np.nanmean(Ra**2))*1e3, np.sqrt(np.nanmean(Rb**2))*1e3, match(rot), w, np.nanpercentile(abs(Ra), 90)*2e3))
    (a0, b0, m0, _, _), (a1, b1, m1, w1, pv) = out
    print(f"{A[:8]:9s} | {a0:4.0f}/{b0:4.0f} -> {a1:4.0f}/{b1:4.0f}            | {pv:5.0f}             | {m0:+.2f} -> {m1:+.2f}                        | {w1.mean():+.2f} {w1.std():.2f}                     | {(m1-w1.mean())/w1.std():+.1f}")
