import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import numpy as np, io, contextlib, sys
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()): import remainder as Rm
ga = np.radians(np.arange(0, 360, 3.0))
def grid(n, sh):
    z, a, R = Rm.rest_map(n); z = z + sh; aa = a % (2*np.pi); o = np.argsort(aa); aa, R = aa[o], R[o]
    G = np.array([np.interp(ga, aa, R[:, j], period=2*np.pi) for j in range(len(z))]).T
    dm = np.min(np.abs(((ga[:, None]-aa[None])+np.pi) % (2*np.pi)-np.pi), axis=1); G[dm > np.radians(4)] = np.nan; return z, G
z1, G1 = grid('UC5408A-hi-pub', 0); z2, G2 = grid('UC5408A-lo-pub', 8.75)
g = np.arange(max(z1.min(), z2.min()), min(z1.max(), z2.max()), 0.25)
X = np.array([np.interp(g, z1, r) for r in G1]); Y0 = np.array([np.interp(g, z2, r) for r in G2])
def c(Y):
    ok = np.isfinite(X) & np.isfinite(Y); x, y = X[ok]-X[ok].mean(), Y[ok]-Y[ok].mean(); return x@y/np.sqrt((x@x)*(y@y))
print("lined up:", round(c(Y0), 2))
v = [c(np.roll(Y0, s, axis=0)) for s in range(10, 110, 3) if abs(s-60) > 8]   # wrong angles (skip ~180 deg, the oval symmetry)
print("wrong angle (30-330 deg off): mean %+.2f, range %+.2f to %+.2f" % (np.mean(v), min(v), max(v)))
v2 = [c(np.roll(Y0, s, axis=1)) for s in range(20, 120, 4)]
print("wrong height (5-30 mm off): mean %+.2f, range %+.2f to %+.2f" % (np.mean(v2), min(v2), max(v2)))
