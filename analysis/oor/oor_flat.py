import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, numpy as np, io, contextlib, sys
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()): import oor_sym as O
from oor_an import resid
from scipy.optimize import least_squares
S = WORK + '/oor/'
jars = ['UC5408A-lo','UC15607-lo-30deg','UC6226-lo','UC4356-hi','UC4978-lo','UC6192-lo','UC15655-lo','UC15626-lo-30deg','UC4354-lo','UC15606-hi-pub','UC15604-hi-pub','Vase-5']
print("per handle side, slices in the middle half of the body. models for radius vs angle psi from the handle (|psi| 25-90 deg):")
print("  flat = circle cut by a vertical flat facing the handle (r = min(c, D/cos psi));  dip = smooth oval-like dip (r = c - b cos^2 psi)")
print(f"{'jar':18s} {'rms circle':>10s} {'flat':>6s} {'dip':>6s}  flat better in   flat edge (deg from handle)  flat depth at 25deg um")
for n in jars:
    z, a, R = resid(n); h = O.out[n]['hline']
    d = json.load(open(S + n + '.json')); P = np.array([[np.nan if v is None else v for v in r] for r in d['P']])
    if P.shape[0] != len(d['ang']): P = P.T
    r0 = np.interp(z, np.array(d['z']), np.nanmean(P, 0))
    deg = np.degrees(a) % 360
    res = []
    for hc in (h, h + 180):
        psi = ((deg - hc + 180) % 360) - 180; sel = (abs(psi) >= 25) & (abs(psi) <= 90)
        ps = np.radians(psi[sel])
        for j in range(len(z)//4, 3*len(z)//4, 4):
            r = r0[j] + R[sel, j]
            e0 = np.sqrt(np.mean((r - r.mean())**2))
            best = None
            for ed in np.radians(np.arange(28, 88, 1.0)):
                # for a given flat edge angle, r = c*min(1, cos(ed)/cos psi): linear in c
                f = np.minimum(1, np.cos(ed)/np.cos(ps)); c = (f @ r)/(f @ f); e = np.sqrt(np.mean((c*f - r)**2))
                # allow a constant offset too, so it competes fairly with the 2-parameter dip
                M2 = np.c_[np.ones_like(ps), f]; cc = np.linalg.lstsq(M2, r, rcond=None)[0]; e = np.sqrt(np.mean((M2 @ cc - r)**2))
                if best is None or e < best[0]: best = (e, ed, cc)
            fb = np.array([best[0]])
            M = np.c_[np.ones_like(ps), np.cos(ps)**2]; fc = r - M @ np.linalg.lstsq(M, r, rcond=None)[0]
            edge = np.degrees(best[1]); cc = best[2]
            dep = -cc[1]*(min(1, np.cos(best[1])/np.cos(np.radians(25))) - 1)*1e3
            res.append((e0, np.sqrt(np.mean(fb**2)), np.sqrt(np.mean(fc**2)), edge, max(dep, 0)))
    r = np.array(res)*np.array([1e3, 1e3, 1e3, 1, 1])
    print(f"{n:18s} {np.median(r[:,0]):10.0f} {np.median(r[:,1]):6.0f} {np.median(r[:,2]):6.0f}  {np.mean(r[:,1] < r[:,2])*100:5.0f}% slices   {np.median(r[:,3]):5.0f}   {np.median(r[:,4]):6.0f}")
