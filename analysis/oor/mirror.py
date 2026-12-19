"""Mirror symmetry of the remainder map (after oval and handle dip removed) about the handle line.
For each candidate mirror axis b (0-180 deg, 3 deg steps): corr( R(z, th), R(z, 2b - th) ).
Report at the handle line, at 90 deg to it, and the spread over axes >20 deg away from both."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import numpy as np, io, contextlib, sys
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()):
    import remainder as Rm
    import oor_sym as O
ga = np.radians(np.arange(0, 360, 3.0))
def grid(a, R):
    aa = a % (2*np.pi); o = np.argsort(aa); aa, R = aa[o], R[o]
    G = np.array([np.interp(ga, aa, R[:, j], period=2*np.pi) for j in range(R.shape[1])]).T
    dm = np.min(np.abs(((ga[:, None]-aa[None])+np.pi) % (2*np.pi)-np.pi), axis=1); G[dm > np.radians(4)] = np.nan
    return G
def mcorr(G, b):
    idx = np.round((2*b - np.arange(0, 360, 3.0)) % 360 / 3).astype(int) % 120
    X, Y = G, G[idx]; ok = np.isfinite(X) & np.isfinite(Y)
    if ok.sum() < 200: return np.nan
    x, y = X[ok]-X[ok].mean(), Y[ok]-Y[ok].mean(); return x@y/np.sqrt((x@x)*(y@y))
if __name__ == "__main__":
    print(f"{'jar':18s} handles | mirror about handle line | about 90 deg to it | other axes mean sd | z-score (handle line)")
    for n, v in O.out.items():
        if v.get('hline') is None or n.startswith(('SYN', 'MASK')) or 'UC15585' in n or n.endswith('F'): continue
        z, a, R = Rm.rest_map(n); G = grid(a, R); h = v['hline'] % 180
        bs = np.arange(0, 180, 3.0); c = np.array([mcorr(G, b) for b in bs])
        d = lambda b, t: abs(((b - t + 90) % 180) - 90)
        oth = c[[d(b, h) > 20 and d(b, h + 90) > 20 for b in bs]]; oth = oth[np.isfinite(oth)]
        ch, cp = mcorr(G, h), mcorr(G, h + 90)
        print(f"{n:18s} {h:5.0f}   | {ch:+.2f}                    | {cp:+.2f}              | {oth.mean():+.2f} {oth.std():.2f} | {(ch-oth.mean())/oth.std():+.1f}")
    