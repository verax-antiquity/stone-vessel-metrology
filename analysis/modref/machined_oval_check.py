"""Are the ovals on machined vessels real, scanner-made, or made by our method?
For every machined and replica vessel (and some references), per height slice: oval size and direction.
  coh      how steady the oval direction is up the vessel (1 = same direction everywhere)
  dir      mean oval direction in the scan's own x-y frame (deg, 0-180)
  oval_lo/mid/hi   oval in the lower, middle and upper third of the height
  R        mean radius (mm); ov/R  oval as a fraction of radius (ppm)
If the scanner made it: directions would cluster in one scanner direction across objects, and the size would scale
with radius. If our handle gaps made it: only vessels with handles would show it, lined up with the handles.
"""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, glob, os, re, numpy as np
S = WORK
grp = {}
for z in glob.glob(S + '/modref/zip/*.zip'):
    g, acc = os.path.basename(z)[:-4].split('-', 1); grp[acc] = g
rows = []
for f in sorted(glob.glob(S + '/oor/MR-*.json')):
    n = os.path.basename(f)[:-5]; g = grp.get(re.match(r'MR-([A-Z]\d+)', n).group(1))
    if g not in ('Machined', 'Replica'): continue
    d = json.load(open(f)); a = np.array(d['ang'], float); P = np.array(d['P'], float)
    if P.shape[0] != len(a): P = P.T
    gaps = np.diff(np.r_[np.degrees(a), np.degrees(a[0]) + 360]); hs = [(np.degrees(a[i]) + gaps[i]/2) % 180 for i in np.where(gaps > 30)[0]]
    ov, th, R = [], [], []
    for j in range(P.shape[1]):
        y = P[:, j]; k = np.isfinite(y)
        if k.sum() < 20: continue
        A = np.c_[np.ones(k.sum()), np.cos(a[k]), np.sin(a[k]), np.cos(2*a[k]), np.sin(2*a[k])]
        c, *_ = np.linalg.lstsq(A, y[k], rcond=None)
        ov.append(np.hypot(c[3], c[4]) * 1e3); th.append(np.arctan2(c[4], c[3])); R.append(c[0])
    if len(ov) < 8: continue
    ov, th, R = map(np.array, (ov, th, R)); om = np.median(ov)
    if om > 1000: continue          # axis-fit failure
    w = np.exp(1j * th); coh = abs(np.mean(w)); dr = (np.degrees(np.angle(np.mean(w))) / 2) % 180
    t = np.array_split(np.arange(len(ov)), 3)
    hd = min([abs(((dr - h) + 90) % 180 - 90) for h in hs], default=np.nan)
    rows.append((n, g, om, coh, dr, [np.median(ov[i]) for i in t], np.mean(R), len(hs), hd))
print(f"{'scan':20s} {'grp':8s} {'oval':>5s} {'coh':>4s} {'dir':>4s}  lo/mid/hi        R mm  ov/R ppm  handles  dir-vs-handle")
for n, g, om, coh, dr, t3, R, nh, hd in rows:
    print(f"{n:20s} {g:8s} {om:5.0f} {coh:4.2f} {dr:4.0f}  {t3[0]:4.0f}/{t3[1]:4.0f}/{t3[2]:4.0f}  {R:5.1f}  {om/R/1e-3*1e-3*1e3:7.0f}  {nh:3d}  {('' if np.isnan(hd) else f'{hd:4.0f}')}")
big = [r for r in rows if r[2] > 40]; small = [r for r in rows if r[2] <= 40]
print(f"\noval > 40 um: {len(big)};  mean coherence {np.mean([r[3] for r in big]):.2f} (small ones {np.mean([r[3] for r in small]):.2f})")
D = np.radians([r[4] for r in big]) * 2
print(f"direction clustering across objects (1 = all same scanner direction, about 0.3 or less = random for n={len(big)}): {abs(np.mean(np.exp(1j*D))):.2f}")
print(f"corr(oval, radius) over all: {np.corrcoef([r[2] for r in rows], [r[6] for r in rows])[0,1]:+.2f}")
print(f"with handles among oval>40: {sum(r[7] > 0 for r in big)}/{len(big)};  among oval<=40: {sum(r[7] > 0 for r in small)}/{len(small)}")
