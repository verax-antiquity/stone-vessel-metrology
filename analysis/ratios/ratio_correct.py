"""Ratio test, corrected.
(1) Holm correction across the 8 tests (7 ratios + phi) using the original log-uniform null.
(2) Fairer null: the original draws ratios evenly over the whole range, so a cluster of real values (handles sit
    60-85% up) can look 'close to targets' just because targets are dense there. Here the chance ratios are
    the real values smeared by a Gaussian of width s in log (s = 3, 5, 8%). That keeps where the cluster is
    but scrambles fine position. A real design rule still beats this, because it puts values ON the targets.
Uses the mean distance (as before) and the median (robust to one outlier, e.g. RV3 handle_z 85%)."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import ANALYSIS
import json, glob, sys, numpy as np
sys.argv = [sys.argv[0], sys.argv[1]]
src = open(ANALYSIS + '/ratios/ratio_test.py').read().split("rng = np.random.default_rng(1)")[0]
exec(src)
rng = np.random.default_rng(2)
orig = {'H/D': .32, 'zD/H': .97, 'rim/D': .03, 'neck/D': .06, 'foot/D': .34, 'handle_z/H': 0.00005, 'rim/foot': .09, 'phi': .83}
ks = sorted(orig, key=orig.get); m = len(ks); holm = {}; run = 0
for i, k in enumerate(ks): run = max(run, min(1, orig[k] * (m - i))); holm[k] = run
print("ratio       orig p  Holm p | smeared-null p (mean dist) s=3% 5% 8% | (median dist) s=3% 5% 8%")
for k, fn in R.items():
    x = np.array([fn(f) for f in F]); x = x[np.isfinite(x) & (x > 0)]
    d, _ = near(x); pm, pd = [], []
    for s in (0.03, 0.05, 0.08):
        sims = [near(x * np.exp(rng.normal(0, s, len(x))))[0] for _ in range(5000)]
        pm.append(np.mean([t.mean() <= d.mean() for t in sims])); pd.append(np.mean([np.median(t) <= np.median(d) for t in sims]))
    print(f"{k:10s}  {orig[k]:6.3f}  {holm[k]:6.3f} | {'':28s}" + ' '.join(f"{p:5.2f}" for p in pm) + "  | " + ' '.join(f"{p:5.2f}" for p in pd))
print(f"phi         {orig['phi']:6.3f}  {holm['phi']:6.3f}")
