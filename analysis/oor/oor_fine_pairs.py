import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import numpy as np, sys
sys.path.insert(0, WORK)
from oor_an import resid
from scipy.ndimage import gaussian_filter1d
g = np.radians(np.arange(0, 360, 1.0))
def fine(n):
    z, a, R = resid(n)
    M = np.c_[[np.ones_like(a)] + sum([[np.cos(k*a), np.sin(k*a)] for k in range(1, 9)], [])].T
    F = gaussian_filter1d(R - M @ np.linalg.lstsq(M, R, rcond=None)[0], 4, axis=1)
    U, s, Vt = np.linalg.svd(F, full_matrices=False); p = U[:, 0]*s[0]*np.sign(Vt[0].sum())
    a = a % (2*np.pi); o = np.argsort(a); v = np.interp(g, a[o], p[o], period=2*np.pi)
    d = np.min(np.abs(((g[:, None]-a[None])+np.pi) % (2*np.pi)-np.pi), axis=1); v[d > np.radians(4)] = np.nan
    return v
def corr(x, y):
    ok = np.isfinite(x) & np.isfinite(y); x, y = x[ok]-x[ok].mean(), y[ok]-y[ok].mean(); return x@y/np.sqrt((x@x)*(y@y))
for a, b in [('UC14996-hi-pub','UC14996-lo-pub'),('UC15603-hi-pub','UC15603-lo-pub'),('UC15604-hi-pub','UC15604-lo-pub'),('UC15606-hi-pub','UC15606-lo-pub'),('Vase-5','vase-5-WM')]:
    x, y = fine(a), fine(b); c = [corr(x, np.roll(y, s)) for s in range(-20, 21)]
    print(f"{a[:7]}: fine pattern match at same angle {corr(x,y):+.2f}; best within +-20deg {max(c):+.2f} at {np.argmax(c)-20:+d}")
