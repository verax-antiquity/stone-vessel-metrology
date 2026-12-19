"""Known-method vessels (ScanCivilization Modern Reference: Handmade / Machined / Replica) and Manchester Museum,
scored with the same out-of-round measures as the Petrie and UnchartedX scans.
Per scan, from its oor grid (radius vs angle x height):
  oval   median 2-per-turn amplitude over height slices (um)
  rest   median rms after removing mean, 1- and 2-per-turn (um)  [lumpiness]
  V1     oval > 40 um
  V3     oval follows the bulge: corr(slice radius, slice oval) > 0.6 and the fitted zero-oval radius
         within 25% of the radius range from the narrowest slice. Computed with or without handles.
  hs     number of handle gaps found
"""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK, ANALYSIS
import json, glob, os, re, numpy as np
S = WORK
grp = {}
for z in glob.glob(S + '/modref/zip/*.zip'):
    g, acc = os.path.basename(z)[:-4].split('-', 1)
    grp[acc] = g
def group(n):
    if n.startswith('MR-'):
        acc = re.match(r'MR-([A-Z]\d+)', n).group(1); return grp.get(acc, '?')
    if n.startswith('MAN-'): return 'Manchester-forgery' if n == 'MAN-11087' else 'Manchester'
    if n.startswith('UC'): return 'Petrie'
    if n.lower().startswith('vase'): return 'UnchartedX'
    if n.startswith('ME'): return 'MaximusEnergy'
    if n.startswith('RV'): return 'ArcSci-ref'
    return None

def score(f):
    d = json.load(open(f)); a = np.array(d['ang'], float); P = np.array(d['P'], float)
    if P.shape[0] != len(a): P = P.T
    g = np.diff(np.r_[np.degrees(a), np.degrees(a[0]) + 360]); hs = int((g > 30).sum())
    ov, R, rest = [], [], []
    for j in range(P.shape[1]):
        y = P[:, j]; k = np.isfinite(y)
        if k.sum() < 20: continue
        A = np.c_[np.ones(k.sum()), np.cos(a[k]), np.sin(a[k]), np.cos(2*a[k]), np.sin(2*a[k])]
        c, *_ = np.linalg.lstsq(A, y[k], rcond=None)
        ov.append(np.hypot(c[3], c[4]) * 1e3); R.append(c[0]); rest.append(np.std(y[k] - A @ c) * 1e3)
    if len(ov) < 8: return None
    ov, R = np.array(ov), np.array(R); om = np.median(ov)
    v3 = None
    if om > 40 and np.ptp(R) > 1:
        al, b = np.polyfit(R, ov, 1); r = np.corrcoef(R, ov)[0, 1]; R0 = -b / al if al else np.nan
        v3 = int(r > 0.6 and abs(R0 - R.min()) < 0.25 * np.ptp(R))
    return om, float(np.median(rest)), int(om > 40), v3, hs, float(np.ptp(d['z']))

# known axis-fit failures (earlier work): Vase-2/-3 raw frames (use their aligned/bowl versions), UC4649
BAD = {'Vase-2', 'Vase-3', 'Vase-2B', 'UC4649'}
rows = []
for f in sorted(glob.glob(S + '/oor/*.json')):
    n = os.path.basename(f)[:-5]
    if n.startswith(('SYN', 'MASK', 'sphere')): continue
    g = group(n)
    if not g: continue
    try: r = score(f)
    except Exception: r = None
    if r: rows.append((g, n) + r)
print(f"{'group':18s} {'scan':22s} {'oval':>6s} {'rest':>5s} V1 V3 hs height")
for g, n, om, rs, v1, v3, hs, h in sorted(rows):
    print(f"{g:18s} {n:22s} {om:6.0f} {rs:5.0f} {v1:2d} {('-' if v3 is None else v3)!s:>2s} {hs:2d} {h:6.0f}")
print("\nGroup summary (one value per object: first capture only)")
seen = {}
for g, n, *r in rows:
    if n.startswith('MR-'): base = re.match(r'MR-[A-Z]\d+', n).group(0)
    elif n.startswith('UC'): base = n.split('-')[0]
    else: base = n
    if n in BAD: continue
    key = (g, base)
    seen.setdefault(key, (g, n, *r))
print(f"{'group':18s} {'n':>3s} {'oval median [range]':>24s} {'rest median':>11s} {'V1 %':>5s} {'V3 % (of oval>40)':>18s}")
for g in sorted({k[0] for k in seen}):
    X = [v for k, v in seen.items() if k[0] == g]
    o = np.array([x[2] for x in X]); rs = np.array([x[3] for x in X]); v1 = np.array([x[4] for x in X])
    v3 = [x[5] for x in X if x[5] is not None]
    print(f"{g:18s} {len(X):3d} {np.median(o):8.0f} [{o.min():5.0f}-{o.max():5.0f}] {np.median(rs):11.0f} {100*v1.mean():5.0f} "
          f"{(f'{100*np.mean(v3):5.0f} (n={len(v3)})' if v3 else '    -'):>18s}")
json.dump(rows, open(ANALYSIS + '/modref/compare.json', 'w'))
