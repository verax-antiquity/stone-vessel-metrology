"""Surface-perpendicular vs z-plane slicing.
A flat (z) slice measures radial error. On a sloped shoulder the error
measured along the surface normal is radial * cos(theta), theta = atan(|dR/dz|).
So z-slices overstate shoulder errors by 1/cos(theta). Here: per slice oval
(2/turn) and residual rms from the oor grids, raw vs normal-corrected, for
the whole body and for the steepest quarter of slices (shoulders).
"""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, glob, numpy as np
S = WORK + '/oor'
print(f"{'jar':22s} {'max slope deg':>13s} | whole body oval um raw/norm | shoulders oval raw/norm | shoulders rms raw/norm")
for f in sorted(glob.glob(S + '/*.json')):
    n = f.split('/')[-1][:-5]
    if n.startswith(('SYN', 'MASK')): continue
    d = json.load(open(f)); z = np.array(d['z']); P = np.array(d['P'], float); a = np.array(d['ang'])
    if P.shape[0] != len(z): P = P.T
    ov = []; rm = []; Rm = []
    for row in P:
        k = np.isfinite(row)
        if k.sum() < 20: ov.append(np.nan); rm.append(np.nan); Rm.append(np.nan); continue
        x = row[k]; A = np.c_[np.ones(k.sum()), np.cos(a[k]), np.sin(a[k]), np.cos(2*a[k]), np.sin(2*a[k])]
        c, *_ = np.linalg.lstsq(A, x, rcond=None)
        ov.append(np.hypot(c[3], c[4]) * 1e3); rm.append((x - A @ c).std() * 1e3); Rm.append(c[0])
    ov, rm, Rm = map(np.array, (ov, rm, Rm))
    ok = np.isfinite(Rm)
    if ok.sum() < 8: continue
    th = np.arctan(np.abs(np.gradient(Rm[ok], z[ok]))); c = np.cos(th)
    o, r = ov[ok], rm[ok]
    sh = th >= np.percentile(th, 75)
    print(f"{n:22s} {np.degrees(th.max()):13.0f} | {np.median(o):6.0f} / {np.median(o*c):6.0f} | {np.median(o[sh]):6.0f} / {np.median((o*c)[sh]):6.0f} | {np.median(r[sh]):5.0f} / {np.median((r*c)[sh]):5.0f}")
