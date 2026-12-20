"""Step test on the trusted radius-bar settings from pivot_steps.json (see that script)."""
import json, os, sys, numpy as np
from fractions import Fraction
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from pivot_steps import step_test
d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pivot_steps.json')))
G = {'UnchartedX': ['Vase', 'Vase-5'], 'Maximus Energy': ['ME2', 'ME4', 'ME5', 'ME7', 'ME8'],
     'modern machined': ['MR-M32', 'MR-M33', 'MR-M34', 'MR-M7', 'MR-M2'],
     'modern handmade': ['MR-E2', 'MR-E9', 'MR-E12', 'MR-A1', 'MR-A2'],
     'Petrie': ['UC15606-lo-pub', 'UC4354-lo-pub', 'UC5408A-lo-pub', 'UC15603-lo-pub', 'UC14996-lo-pub']}
units = np.arange(4, 50, 0.1)
simple = sorted({float(Fraction(a, b)) for b in range(1, 5) for a in range(1, 4 * b + 1)})
def ratio_err(R):
    R = sorted(R); e = [min(abs(np.log(x / R[-1] / s)) for s in simple) for x in R[:-1]]; return np.mean(e) if e else np.nan
rng = np.random.default_rng(2)
print(f"{'group':16s} {'n arcs':>6s} | {'radii: unit mm, score, p':>26s} | {'pivot r: unit, p':>18s} | {'pivot z: unit, p':>18s} | {'simple-ratio err, p':>20s}")
for g, names in G.items():
    st = [a for n in names if n in d for a in d[n]['stable']]
    R = [a['R'] for a in st if a['R'] < 1000]; rc = [abs(a['rc']) for a in st if a['R'] < 1000]
    zc = [a['zc'] - min(b['z'][0] for b in d[n]['arcs6']) for n in names if n in d for a in d[n]['stable'] if a['R'] < 1000]
    if len(R) < 4: print(f'{g:16s} too few'); continue
    sR, uR, pR = step_test(R, units); _, ur, pr = step_test(rc, units); _, uz, pz = step_test(zc, units)
    per = [[a['R'] for a in d[n]['stable'] if a['R'] < 1000] for n in names if n in d]
    per = [x for x in per if len(x) >= 2]; e = np.nanmean([ratio_err(x) for x in per])
    null = [np.nanmean([ratio_err(list(np.array(x) * rng.uniform(0.75, 1.25, len(x)))) for x in per]) for _ in range(1000)]
    pe = (1 + sum(v <= e for v in null)) / 1001
    print(f"{g:16s} {len(R):6d} | {uR:8.1f} {sR:6.2f} p={pR:5.2f} | {ur:6.1f} p={pr:5.2f} | {uz:6.1f} p={pz:5.2f} | {e:9.3f} p={pe:5.2f}")
