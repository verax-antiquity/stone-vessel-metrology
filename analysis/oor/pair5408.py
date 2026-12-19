import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, numpy as np, io, contextlib, sys
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()):
    import oor_sym as O
    import remainder as Rm
from pair_ovaldip import per_z
from oor_an import resid
from scipy.ndimage import gaussian_filter
Sd = WORK + '/oor/'
def r0(n):
    d = json.load(open(Sd + n + '.json')); P = np.array([[np.nan if q is None else q for q in r] for r in d['P']])
    if P.shape[0] != len(d['ang']): P = P.T
    return np.array(d['z']), np.nanmean(P, 0)
def dzfit(a, b):
    za, ra = r0(a); zb, rb = r0(b); best = None
    for dz in np.arange(-25, 25.01, 0.25):
        lo, hi = max(za.min(), zb.min()+dz), min(za.max(), zb.max()+dz)
        if hi - lo < 15: continue
        g = np.arange(lo, hi, 0.25); e = np.sqrt(np.mean((np.interp(g, za, ra) - np.interp(g-dz, zb, rb))**2))
        if best is None or e < best[0]: best = (e, dz)
    return best
pairs = [('UC5408A-hi-pub', 'UC5408A-lo-pub'), ('UC5408A-lo-pub', 'UC5408A-lo'), ('UC5408A-hi-pub', 'UC5408A-lo')]
for a_, b_ in pairs:
    e, dz = dzfit(a_, b_)
    print(f"\n{a_} vs {b_}: height shift {dz:+.2f} mm (radius rms {e*1e3:.0f} um); handle lines {O.out[a_]['hline']:.0f} / {O.out[b_]['hline']:.0f} deg; whole oval {O.out[a_]['oval']:.0f} / {O.out[b_]['oval']:.0f} um")
    za, Ca, da = per_z(a_, O.out[a_]['hline']); zb, Cb, db = per_z(b_, O.out[b_]['hline']); zb = zb + dz
    g = np.arange(max(za.min(), zb.min()), min(za.max(), zb.max()), 0.25)
    A = np.interp(g, za, Ca.real) + 1j*np.interp(g, za, Ca.imag); B = np.interp(g, zb, Cb.real) + 1j*np.interp(g, zb, Cb.imag)
    DA, DB = np.interp(g, za, da), np.interp(g, zb, db); line = O.out[a_]['hline']
    for tag, C, D in ((a_, A, DA), (b_, B, DB)):
        print(f"  {tag:15s} " + '  '.join(f"{abs(C[i].mean())*1e3:4.0f}/{abs(((np.degrees(np.angle(C[i].mean()))/2 - line + 90) % 180) - 90):2.0f} {D[i].mean()*1e3:+5.0f}" for i in np.array_split(np.arange(len(g)), 5)))
    print(f"  agreement: oval {np.real(np.vdot(A,B))/np.linalg.norm(A)/np.linalg.norm(B):+.2f}  dip {np.corrcoef(DA,DB)[0,1]:+.2f}  mean dip {DA.mean()*1e3:+.0f}/{DB.mean()*1e3:+.0f} um")
    # remainder maps
    ga = np.radians(np.arange(0, 360, 3.0))
    def grid(n, sh):
        z, a, R = Rm.rest_map(n); z = z + sh; aa = a % (2*np.pi); o = np.argsort(aa); aa, R = aa[o], R[o]
        G = np.array([np.interp(ga, aa, R[:, j], period=2*np.pi) for j in range(len(z))]).T
        dm = np.min(np.abs(((ga[:, None]-aa[None])+np.pi) % (2*np.pi)-np.pi), axis=1); G[dm > np.radians(4)] = np.nan; return z, G
    z1, G1 = grid(a_, 0); z2, G2 = grid(b_, dz)
    X = np.array([np.interp(g, z1, r) for r in G1]); Y = np.array([np.interp(g, z2, r) for r in G2]); ok = np.isfinite(X) & np.isfinite(Y)
    for sm, tag in ((0, 'raw'), (1, 'broad')):
        x, y = (X, Y) if not sm else (gaussian_filter(np.nan_to_num(X), (1, 4)), gaussian_filter(np.nan_to_num(Y), (1, 4)))
        x, y = x[ok]-x[ok].mean(), y[ok]-y[ok].mean(); print(f"  remainder map match ({tag}): {x@y/np.sqrt((x@x)*(y@y)):+.2f}")
