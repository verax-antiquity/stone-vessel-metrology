import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import numpy as np, io, contextlib, sys
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()): import null5408 as N
from scipy.ndimage import gaussian_filter
for j, dz in [('UC5408A', 8.75), ('UC14996', -1.0), ('UC15603', 7.2), ('UC15606', 6.8), ('UC15604', 9.8)]:
    z1, G1 = N.grid(j + '-hi-pub', 0); z2, G2 = N.grid(j + '-lo-pub', dz)
    g = np.arange(max(z1.min(), z2.min()), min(z1.max(), z2.max()), 0.25)
    X = np.array([np.interp(g, z1, r) for r in G1]); Y0 = np.array([np.interp(g, z2, r) for r in G2])
    def c(Y):
        ok = np.isfinite(X) & np.isfinite(Y); x, y = X[ok]-X[ok].mean(), Y[ok]-Y[ok].mean(); return x@y/np.sqrt((x@x)*(y@y))
    wa = [c(np.roll(Y0, s, axis=0)) for s in range(10, 110, 3) if abs(s-60) > 8]
    wz = [c(np.roll(Y0, s, axis=1)) for s in range(20, 120, 4)]
    # also: height-only part (mean over angle per height removed) -> pure round-the-jar pattern
    Xm = X - np.nanmean(X, 0); Ym = Y0 - np.nanmean(Y0, 0); ok = np.isfinite(Xm) & np.isfinite(Ym)
    x, y = Xm[ok]-Xm[ok].mean(), Ym[ok]-Ym[ok].mean(); cm = x@y/np.sqrt((x@x)*(y@y))
    print(f"{j}: lined up {c(Y0):+.2f} | wrong angle {np.mean(wa):+.2f} ({min(wa):+.2f}..{max(wa):+.2f}) | wrong height {np.mean(wz):+.2f} | with per-height average removed {cm:+.2f}")
