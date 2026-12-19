"""Per-jar 'workmanship' table for the Petrie jars (one capture each), to look for clustering.
oval_um: median 2-per-turn; bulge_r: oval vs radius correlation; rest_um: rms after removing k<=4 per slice,
smoothed over 3 mm (lumps/local errors); wall_off: bore offset (mm, wall map); H: height (mm)."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import ANALYSIS
import sys, json, glob, numpy as np
sys.path.insert(0, ANALYSIS + '/machine'); from flankpass import load, S
from scipy.ndimage import uniform_filter1d
wall = {}
for line in open(ANALYSIS + '/machine/wall_an.txt'):
    p = line.split()
    if len(p) > 4 and p[0] != 'jar':
        try: wall[p[0].split('-')[0]] = float(p[3])
        except ValueError: pass
pick = {}
for f in sorted(glob.glob(S + '/oor/UC*.json')):
    n = f.split('/')[-1][:-5]; b = n.split('-')[0]
    if b not in pick or ('-lo' in n and '-lo' not in pick[b]): pick[b] = n
rows = []
for b, n in sorted(pick.items()):
    try: a, P, z, hs = load(n)
    except Exception: continue
    ar = np.radians(a); ov, R, rest = [], [], []
    for j in range(P.shape[1]):
        y = P[:, j]; k = np.isfinite(y)
        if k.sum() < 20: continue
        A = np.c_[[np.ones(k.sum())] + sum([[np.cos(m*ar[k]), np.sin(m*ar[k])] for m in (1, 2, 3, 4)], [])].T
        c, *_ = np.linalg.lstsq(A, y[k], rcond=None)
        ov.append(np.hypot(c[3], c[4]) * 1e3); R.append(c[0]); rr = np.full(len(y), np.nan); rr[k] = y[k] - A @ c; rest.append(rr)
    if len(ov) < 8: continue
    ov, R = np.array(ov), np.array(R); rest = np.array(rest)
    sm = uniform_filter1d(np.nan_to_num(rest), max(1, int(3 / max(z[1] - z[0], 1e-3))), axis=0)
    rows.append((b, len(hs), np.ptp(z), np.median(ov), np.corrcoef(R, ov)[0, 1], np.sqrt(np.nanmean(np.where(np.isfinite(rest), sm, np.nan) ** 2)) * 1e3, wall.get(b, np.nan)))
print(f"{'jar':9s} handles  z-span  oval_um  bulge_r  rest_um  wall_off_mm")
for r in sorted(rows, key=lambda r: r[3]): print(f"{r[0]:9s} {r[1]:5d}  {r[2]:6.0f}  {r[3]:7.0f}  {r[4]:+7.2f}  {r[5]:7.0f}  {r[6]:9.2f}")
X = np.array([[np.log(r[3]), r[4], np.log(r[5])] for r in rows])
print("\ncorrelations (log oval, bulge_r, log rest):\n", np.round(np.corrcoef(X.T), 2))
json.dump(rows, open(ANALYSIS + '/machine/skill_table.json', 'w'))
