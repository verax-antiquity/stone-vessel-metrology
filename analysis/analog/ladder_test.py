"""Do the fitted arc radii sit on a geometric ladder R = R0 * q^n (Qvist's R(n) = (sqrt6/2)^n, q = 1.2247)?
Test within each vessel (free R0): score = |mean exp(2 pi i log R / log q)|, for q = sqrt6/2 and for the
best q in 1.05-2.0; p from radii smeared by +-25% (same as step_test)."""
import json, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from step_test import G
d = json.load(open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'pivot_steps.json')))
rng = np.random.default_rng(4); Q = np.sqrt(6) / 2; qs = np.linspace(1.05, 2.0, 400)
def score(R, q): return abs(np.mean(np.exp(2j * np.pi * np.log(R) / np.log(q))))
def pval(R, f, n=2000):
    s = f(R); return s, (1 + sum(f(R * rng.uniform(0.75, 1.25, len(R))) >= s for _ in range(n))) / (n + 1)
print(f"{'vessel':15s} {'radii mm':40s} {'sqrt6/2: score p':>18s} {'best q: q score p':>22s}")
allp = []
for g, names in G.items():
    for n in names:
        if n not in d: continue
        R = np.array([a['R'] for a in d[n]['stable'] if a['R'] < 1000])
        if len(R) < 3: continue
        s1, p1 = pval(R, lambda x: score(x, Q))
        sb, pb = pval(R, lambda x: max(score(x, q) for q in qs), n=300)
        qb = qs[np.argmax([score(R, q) for q in qs])]
        allp.append((g, p1))
        print(f"{n:15s} {' '.join(f'{x:.0f}' for x in R):40s} {s1:8.2f} p={p1:5.2f} {qb:7.3f} {sb:5.2f} p={pb:5.2f}")
print('\nvessels with sqrt6/2 ladder p<0.05:', sum(p < 0.05 for _, p in allp), 'of', len(allp))
