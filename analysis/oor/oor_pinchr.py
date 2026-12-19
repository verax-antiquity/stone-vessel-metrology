import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, numpy as np, io, contextlib, sys
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()): import oor_sym as O
from oor_an import resid
S = WORK + '/oor/'
jars = ['UC4978-lo','UC6192-lo','UC6226-lo','UC15607-lo-30deg','UC15626-lo-30deg','UC15655-lo','UC4354-lo','UC4356-hi','UC5408A-lo','UC14996-hi-pub','UC15606-hi-pub']
print("does the pinch follow the jar's width? corr(pinch depth, mean radius) and radius at the bands")
for n in jars:
    z, a, R = resid(n); h = O.out[n]['hline']
    d = json.load(open(S + n + '.json')); P = np.array([[np.nan if v is None else v for v in r] for r in d['P']])
    if P.shape[0] != len(d['ang']): P = P.T
    r0 = np.interp(z, np.array(d['z']), np.nanmean(P, 0))
    dd = np.degrees(a) % 360; dd = np.minimum(abs(((dd - h + 180) % 360) - 180), abs(((dd - h) % 360) - 180))
    pz = -(R[(dd>=25)&(dd<45)].mean(0) - R[(dd>=60)&(dd<=90)].mean(0)) * 1e3
    b = np.array_split(np.arange(len(z)), 8)
    print(f"{n:18s} corr {np.corrcoef(pz, r0)[0,1]:+.2f} | radius mm " + ' '.join(f"{r0[i].mean():5.1f}" for i in b))
