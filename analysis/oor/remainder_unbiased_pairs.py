"""Repeat-scan remainder match with the unbiased remainder (oval removed, 5 mm high-pass in z),
against a wrong-angle baseline (lo map turned by 30-150 deg and 210-330 deg)."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import numpy as np, io, contextlib, sys, json
sys.path.insert(0, WORK)
from oor_an import resid
from scipy.ndimage import gaussian_filter1d
from mirror import grid
DZ = 0.25; S = WORK + '/oor/'
def r0(n):
    d = json.load(open(S + n + '.json')); P = np.array([[np.nan if q is None else q for q in r] for r in d['P']], float)
    if P.shape[0] != len(d['ang']): P = P.T
    return np.array(d['z']), np.nanmean(P, 0)
def dzfit(a, b):
    za, ra = r0(a); zb, rb = r0(b); best = None
    for dz in np.arange(-25, 25.01, 0.25):
        lo, hi = max(za.min(), zb.min()+dz), min(za.max(), zb.max()+dz)
        if hi - lo < 15: continue
        g = np.arange(lo, hi, 0.25); e = np.sqrt(np.mean((np.interp(g, za, ra) - np.interp(g-dz, zb, rb))**2))
        if best is None or e < best[0]: best = (e, dz)
    return best[1]
def unbiased(n):
    z, a, R = resid(n); M = np.c_[np.cos(2*a), np.sin(2*a)]
    R = R - M @ np.linalg.lstsq(M, R, rcond=None)[0]; return z, a, R - gaussian_filter1d(R, 5/DZ, axis=1)
pairs = [('UC14996-hi-pub', 'UC14996-lo-pub', 0), ('UC15603-hi-pub', 'UC15603-lo-pub', 0), ('UC15604-hi-pub', 'UC15604-lo-pub', 0),
         ('UC15606-hi-pub', 'UC15606-lo-pub', 0), ('UC5408A-hi-pub', 'UC5408A-lo-pub', 0), ('UC4354-hi-pub', 'UC4354-lo-pub', 0),
         ('UC15626-hi-pub', 'UC15626-lo-pubF', 186), ('Vase-5', 'vase-5-WM', 0),
         ('UC15607-hi-30deg-pub', 'UC15607-lo-30deg-pub', 0), ('UC15607-hi-30deg-pub', 'UC15607-lo-30deg-pub', 180),
         ('UC4356-hi-pub', 'UC4356-lo-30deg-pub', 0), ('UC4356-hi-pub', 'UC4356-lo-30deg-pub', 180)]
print("pair | match at the true angle | wrong angles mean sd | z")
for a_, b_, rot in pairs:
    dz = dzfit(a_, b_); zh, ah, Rh = unbiased(a_); zl, al, Rl = unbiased(b_); zl = zl + dz
    g = np.arange(max(zh.min(), zl.min()), min(zh.max(), zl.max()), 0.25)
    X = np.array([np.interp(g, zh, r) for r in grid(ah, Rh)])
    def match(o):
        Y = np.array([np.interp(g, zl, r) for r in grid(al + np.radians(o), Rl)]); ok = np.isfinite(X) & np.isfinite(Y)
        x, y = X[ok]-X[ok].mean(), Y[ok]-Y[ok].mean(); return x@y/np.sqrt((x@x)*(y@y))
    c0 = match(rot); w = np.array([match(rot + o) for o in list(range(30, 151, 6)) + list(range(210, 331, 6))])
    print(f"{a_[:7]:8s} rot{rot:3d} | {c0:+.2f} | {w.mean():+.2f} {w.std():.2f} | {(c0-w.mean())/w.std():+.1f}")
