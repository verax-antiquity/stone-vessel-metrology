"""Why did the mirrored lo scan match the hi scan? Repeat flip15626.py with the unbiased remainder of
mirror2.py (oval removed, 5 mm high-pass in z, no psi-band dip removal), and also show how mirror-symmetric
each map is about the line at 90 deg to the handles."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import numpy as np, io, contextlib, sys
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()):
    import remainder as Rm
    import oor_sym as O
from oor_an import resid
from scipy.ndimage import gaussian_filter1d, gaussian_filter
from mirror import grid, mcorr
DZ = 0.25; DZSH = -2.25
def unbiased(n):
    z, a, R = resid(n); M = np.c_[np.cos(2*a), np.sin(2*a)]
    R = R - M @ np.linalg.lstsq(M, R, rcond=None)[0]; return z, a, R - gaussian_filter1d(R, 5/DZ, axis=1)
for tag, fn in (("biased (dip removed by angle bands, as used before)", Rm.rest_map), ("unbiased (oval + 5 mm high-pass)", unbiased)):
    zh, ah, Rh = fn('UC15626-hi-pub'); zl, al, Rl = fn('UC15626-lo-pubF'); zl = zl + DZSH
    Gh = grid(ah, Rh); g = np.arange(max(zh.min(), zl.min()), min(zh.max(), zl.max()), 0.25)
    X = np.array([np.interp(g, zh, r) for r in Gh])
    def match(a2):
        G = grid(a2, Rl); Y = np.array([np.interp(g, zl, r) for r in G]); ok = np.isfinite(X) & np.isfinite(Y)
        x, y = X[ok]-X[ok].mean(), Y[ok]-Y[ok].mean(); return x@y/np.sqrt((x@x)*(y@y))
    offs = np.arange(0, 360, 3); rot = np.array([match(al + np.radians(o)) for o in offs]); mir = np.array([match(-al + np.radians(o)) for o in offs])
    print(f"\n{tag}\n  rotation: at 186 deg {rot[62]:+.2f}, best {rot.max():+.2f} at {offs[rot.argmax()]} | mirror: best {mir.max():+.2f} at {offs[mir.argmax()]}"
          f" | spread over all offsets sd {np.r_[rot, mir].std():.2f}")
    for n, fn_n in (('UC15626-hi-pub', None), ('UC15626-lo-pubF', None)):
        z, a, R = fn(n); G = grid(a, R); h = O.out[n]['hline'] % 180
        print(f"  {n:16s} self-mirror about handle line {mcorr(G, h):+.2f}, about 90 deg to it {mcorr(G, h+90):+.2f}")
