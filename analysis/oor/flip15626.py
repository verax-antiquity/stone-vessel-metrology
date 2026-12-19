"""UC15626 remainder check: correlate hi remainder map with the lo map for every rotation offset,
with the lo scan flipped as a rotation (angle -> -angle, physically possible) and as a mirror (angle kept)."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, numpy as np, io, contextlib, sys
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()):
    import remainder as Rm
from scipy.ndimage import gaussian_filter
S = WORK + '/oor/'
DZSH = -2.25
ga = np.radians(np.arange(0, 360, 3.0))
def grid(z, a, R):
    aa = a % (2*np.pi); o = np.argsort(aa); aa, R = aa[o], R[o]
    G = np.array([np.interp(ga, aa, R[:, j], period=2*np.pi) for j in range(len(z))]).T
    dm = np.min(np.abs(((ga[:, None]-aa[None])+np.pi) % (2*np.pi)-np.pi), axis=1); G[dm > np.radians(4)] = np.nan
    return G
zh, ah, Rh = Rm.rest_map('UC15626-hi-pub'); Gh = grid(zh, ah, Rh)
zl, al, Rl = Rm.rest_map('UC15626-lo-pubF')      # already flipped: angle -> -angle
zl = zl + DZSH
g = np.arange(max(zh.min(), zl.min()), min(zh.max(), zl.max()), 0.25)
X = np.array([np.interp(g, zh, r) for r in Gh])
def match(a2, broad):
    G = grid(zl, a2, Rl); Y = np.array([np.interp(g, zl, r) for r in G]); ok = np.isfinite(X) & np.isfinite(Y)
    x, y = (gaussian_filter(np.nan_to_num(X), (1, 4)), gaussian_filter(np.nan_to_num(Y), (1, 4))) if broad else (X, Y)
    x, y = x[ok]-x[ok].mean(), y[ok]-y[ok].mean(); return x@y/np.sqrt((x@x)*(y@y))
for tag, base in (("rotation flip (angle -> -angle)", al), ("mirror (angle kept)", -al)):
    for broad in (0, 1):
        offs = np.arange(0, 360, 3); c = np.array([match(base + np.radians(o), broad) for o in offs])
        near = [c[i] for i, o in enumerate(offs) if min(o % 180, 180 - o % 180) <= 12]
        far = c[[min(o % 180, 180 - o % 180) > 30 for o in offs]]
        print(f"{tag:32s} {'broad' if broad else 'raw  '}: at 0 deg {c[0]:+.2f} | best {c.max():+.2f} at {offs[c.argmax()]} deg"
              f" | 180 deg {c[60]:+.2f} | wrong-angle (>30 deg off handle line) mean {far.mean():+.2f} sd {far.std():.2f}")
