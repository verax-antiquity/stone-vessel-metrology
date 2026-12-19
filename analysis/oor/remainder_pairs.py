import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import numpy as np, io, contextlib, sys
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()): import remainder as Rm
from scipy.ndimage import gaussian_filter
DZ = {'UC14996': -1.0, 'UC15603': 7.2, 'UC15604': 9.8, 'UC15606': 6.8}
g_a = np.radians(np.arange(0, 360, 3.0))
def grid(n, shift):
    z, a, R = Rm.rest_map(n); z = z + shift; o = np.argsort(a % (2*np.pi)); aa = (a % (2*np.pi))[o]; R = R[o]
    G = np.array([np.interp(g_a, aa, R[:, j], period=2*np.pi) for j in range(len(z))]).T
    dmin = np.min(np.abs(((g_a[:, None] - aa[None]) + np.pi) % (2*np.pi) - np.pi), axis=1); G[dmin > np.radians(4)] = np.nan
    return z, G
for j, dz in DZ.items():
    zh, Gh = grid(j + '-hi-pub', 0); zl, Gl = grid(j + '-lo-pub', dz)
    gz = np.arange(max(zh.min(), zl.min()), min(zh.max(), zl.max()), 0.25)
    A = np.array([np.interp(gz, zh, r) for r in Gh]); B = np.array([np.interp(gz, zl, r) for r in Gl])
    for sm, tag in ((0, 'raw'), (2, 'smoothed (broad waves)')):
        X, Y = (A, B) if sm == 0 else (gaussian_filter(np.nan_to_num(A), sm*1.0), gaussian_filter(np.nan_to_num(B), sm*4.0))
        ok = np.isfinite(A) & np.isfinite(B); x, y = X[ok] - X[ok].mean(), Y[ok] - Y[ok].mean()
        print(f"{j} remainder map match, {tag}: {x @ y / np.sqrt((x @ x) * (y @ y)):+.2f}")
