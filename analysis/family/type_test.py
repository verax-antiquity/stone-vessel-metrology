"""Is the shape family just 'same jar type'?
One capture per jar (the capture covering the most height). Distance = rms of r/Rmax over z/H (x1000),
raw and with a best-fit z shift/stretch (to soften coverage differences). Compare the family's
internal distances to the distances among all other two-lug Petrie jars (same broad type)."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, glob, numpy as np, itertools
S = WORK
D = {}
for f in glob.glob(S + '/extra/*.json'):
    d = json.load(open(f)); n = d['name']
    if n.startswith(('MASK', 'SYN')): continue
    p = np.array([np.nan if x is None else x for x in d['profile']]) / d['Rmax']
    jar = n.split('-')[0]
    nl = len(d['lugs'])
    if jar not in D or d['H'] > D[jar][1]: D[jar] = (p, d['H'], d['Rmax'], nl, n)
t = np.linspace(0, 1, 101)
def dist(a, b, fit):
    best = np.inf
    for sh in (np.linspace(-0.1, 0.1, 21) if fit else [0]):
        for st in (np.linspace(0.9, 1.1, 11) if fit else [1]):
            bb = np.interp((t - 0.5) * st + 0.5 + sh, t, b, left=np.nan, right=np.nan)
            ok = np.isfinite(a) & np.isfinite(bb)
            if ok.sum() < 60: continue
            best = min(best, np.sqrt(np.mean((a[ok] - bb[ok])**2)) * 1e3)
    return best
fam = ['UC4354', 'UC4356', 'UC15606', 'UC4978', 'UC6226']
two = [j for j in D if j.startswith('UC') and D[j][3] == 2]
print('two-lug Petrie jars used:', len(two), sorted(two))
print('captures:', {j: D[j][4] for j in sorted(two)})
for fit in (False, True):
    inn = [dist(D[a][0], D[b][0], fit) for a, b in itertools.combinations(fam, 2)]
    out = [dist(D[a][0], D[b][0], fit) for a, b in itertools.combinations([j for j in two if j not in fam], 2)]
    cross = [dist(D[a][0], D[b][0], fit) for a in fam for b in two if b not in fam]
    q = lambda v: f"median {np.median(v):5.1f}  min {np.min(v):5.1f}  max {np.max(v):5.1f}  (n {len(v)})"
    print(f"\n{'best-fit z shift/stretch' if fit else 'raw'}:")
    print("  within family     ", q(inn))
    print("  other 2-lug pairs ", q(out))
    print("  family vs others  ", q(cross))
    allp = sorted([(dist(D[a][0], D[b][0], fit), a, b) for a, b in itertools.combinations(two, 2)])
    print("  10 closest pairs of all two-lug jars:", ', '.join(f"{a}/{b} {x:.1f}" for x, a, b in allp[:10]))
    # permutation: random 5-jar sets, how often is their median internal distance <= family's
    rng = np.random.default_rng(0); M = {(a, b): dist(D[a][0], D[b][0], fit) for a, b in itertools.combinations(two, 2)}
    g = lambda a, b: M.get((a, b), M.get((b, a)))
    fm = np.median(inn); cnt = 0; N = 5000
    for _ in range(N):
        s = rng.choice(two, 5, replace=False)
        if np.median([g(a, b) for a, b in itertools.combinations(s, 2)]) <= fm: cnt += 1
    print(f"  random 5-jar sets as tight as the family: {cnt}/{N}")
print("\nsizes (H, Rmax mm):", {j: (round(D[j][1]), round(D[j][2])) for j in fam})
