"""Do Naqada jar sizes sit on multiples of a common unit?
Measurements: max diameter (2*Rmax from scan), rim and base diameters (scan plane fits), and catalogue height.
For each trial unit u (5-80 mm) score = |mean exp(2 pi i x/u)| (Rayleigh-type phase concentration).
Null: same measurements multiplied by random factors 0.8-1.25 (keeps the spread, breaks any unit), 2000 runs,
taking the max score over all u each time (so searching many units is paid for)."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, glob, numpy as np
S = WORK
idx = json.load(open(S + '/p1225/x/object-index-v1.json'))['objects']
cat = {o['accession']: o['catalogue'] for o in idx}
best = {}
for f in glob.glob(S + '/extra/*.json'):
    d = json.load(open(f)); j = d['name'].split('-')[0]
    if j in cat and (j not in best or d['H'] > best[j]['H']): best[j] = d
X, lab = [], []
for j, d in sorted(best.items()):
    X.append(2 * d['Rmax']); lab.append(j + ' Dmax')
    for t in ('rim', 'base'):
        if d.get(t) and d[t]['radius_mm'] > 5: X.append(2 * d[t]['radius_mm']); lab.append(j + ' ' + t)
    h = [x['value'] for x in cat[j]['dimensions'] if x['label'] == 'Height']
    if h:
        v = h[0] * (10 if h[0] < 50 else 1); X.append(v); lab.append(j + ' H(cat)')
X = np.array(X); U = np.arange(5, 80.01, 0.1)
def score(x): return np.abs(np.exp(2j * np.pi * x[None, :] / U[:, None]).mean(1))
s = score(X); rng = np.random.default_rng(0)
null = np.array([score(X * rng.uniform(0.8, 1.25, len(X))).max() for _ in range(2000)])
print(f"n measurements {len(X)} from {len(best)} jars")
top = np.argsort(s)[::-1]; shown = []
for k in top:
    if all(abs(U[k] - u) > 2 for u in shown): shown.append(U[k])
    if len(shown) == 6: break
for u in shown:
    sc = s[np.argmin(abs(U - u))]
    print(f"unit {u:5.1f} mm  score {sc:.3f}  p(max over all units, null) {np.mean(null >= sc):.3f}")
print("reference units: digit ~18.7, palm ~75 mm (dynastic; predynastic unknown)")
for u in (18.7, 75 / 4 * 2, 75.0):
    k = np.argmin(abs(U - u)); print(f"  at {u:5.1f}: score {s[k]:.3f}")
print("\nper-jar fits to best unit %.1f mm:" % shown[0])
for x, l in zip(X, lab): print(f"  {l:18s} {x:6.1f} mm = {x/shown[0]:5.2f} units")
