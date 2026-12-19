"""Is each oval symmetric with itself?
Per height slice (out-of-round grid, handle zones already excluded): least-squares fit of lobes k=1..4.
 - lobe imbalance: the two bulges (and the two flats) of a pure k=2 oval are equal. Reconstruct k=2+k=3 (k=3 makes
   one end fatter than the other -> egg/teardrop) and measure |bulge1-bulge2| and |flat1-flat2| as % of the oval.
 - angle imbalance: the two bulges of a true ellipse are 180 deg apart; report the departure.
 - repeat scans of the same jar show how much of this is noise (same jar => should agree)."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import ANALYSIS
import json, glob, sys, numpy as np
rows = {}
for f in sorted(glob.glob(sys.argv[1] + '/*.json')):
    n = f.split('/')[-1][:-5]
    if n.startswith(('MASK', 'SYN')): continue
    d = json.load(open(f)); P = np.array(d['P'], float); a = np.array(d['ang'], float)
    if P.shape[0] != len(a): P = P.T
    res = []
    for j in range(P.shape[1]):
        r = P[:, j]; ok = np.isfinite(r)
        if ok.sum() < 30: continue
        A = np.c_[np.ones(ok.sum())] ; cols = [np.ones_like(a)]
        for k in (1, 2, 3, 4): cols += [np.cos(k*a), np.sin(k*a)]
        M = np.array(cols).T; c = np.linalg.lstsq(M[ok], r[ok], rcond=None)[0]
        o2 = np.hypot(c[3], c[4]); 
        if o2 < 0.02: continue          # skip slices with oval < 20 um (noise)
        t = np.radians(np.arange(0, 360, 0.5)); 
        rec = c[3]*np.cos(2*t) + c[4]*np.sin(2*t) + c[5]*np.cos(3*t) + c[6]*np.sin(3*t) + c[7]*np.cos(4*t) + c[8]*np.sin(4*t)
        # find the two biggest maxima and minima separated by >= 90 deg
        def two(x, sign):
            i1 = np.argmax(sign*x); d_ = np.abs(((np.arange(len(t)) - i1)*0.5 + 180) % 360 - 180)
            y = np.where(d_ >= 90, sign*x, -np.inf); i2 = np.argmax(y); return i1, i2
        M1, M2 = two(rec, 1); m1, m2 = two(rec, -1)
        bulge = abs(rec[M1] - rec[M2]) / (2*o2); flat = abs(rec[m1] - rec[m2]) / (2*o2)
        sep = abs(((M2 - M1)*0.5 + 180) % 360 - 180)
        res.append((o2*1e3, bulge*100, flat*100, abs(180 - sep), np.hypot(c[5], c[6])/o2*100))
    if len(res) >= 5: rows[n] = np.array(res)
print("jar                      slices  oval um | bulge imbal %  flat imbal %  bulges off 180 deg | k3/k2 %   (median per slice)")
for n, R in rows.items():
    m = np.median(R, 0)
    print(f"{n:24s} {len(R):5d}  {m[0]:6.0f} | {m[1]:10.0f}   {m[2]:10.0f}   {m[3]:12.0f}        | {m[4]:5.0f}")
json.dump({n: np.median(R, 0).tolist() for n, R in rows.items()}, open(ANALYSIS + '/oor/oval_selfsym.json', 'w'))
