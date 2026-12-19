"""Does the oval amplitude grow with the bulge (R - Rmin: pressed straight abrader) or in proportion to R
(scaled ellipse: oval chuck, tilted set-up), or stay constant (fixed eccentric)?  Fit oval(z) = a*R(z) + b."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import ANALYSIS
import sys, json, numpy as np
sys.path.insert(0, ANALYSIS + '/machine'); from flankpass import load
print(f"{'jar':20s} {'a (um/mm)':>9s} {'b um':>7s} {'zero at R mm':>12s} {'Rmin..Rmax':>14s}  r   verdict")
for n in sys.argv[1:]:
    a, P, z, hs = load(n); ar = np.radians(a); ov = []; R = []
    for j in range(P.shape[1]):
        y = P[:, j]; k = np.isfinite(y)
        A = np.c_[np.ones(k.sum()), np.cos(ar[k]), np.sin(ar[k]), np.cos(2*ar[k]), np.sin(2*ar[k])]
        c, *_ = np.linalg.lstsq(A, y[k], rcond=None); ov.append(np.hypot(c[3], c[4]) * 1e3); R.append(c[0])
    ov, R = np.array(ov), np.array(R); al, b = np.polyfit(R, ov, 1); r = np.corrcoef(R, ov)[0, 1]
    R0 = -b / al if al else np.nan
    v = 'bulge (zero near Rmin)' if abs(R0 - R.min()) < 0.25 * (R.max() - R.min()) else ('proportional (zero near R=0)' if abs(R0) < 0.3 * R.min() else 'other')
    print(f"{n:20s} {al:9.1f} {b:7.0f} {R0:12.1f} {R.min():6.1f}..{R.max():5.1f}  {r:4.2f}  {v}")
