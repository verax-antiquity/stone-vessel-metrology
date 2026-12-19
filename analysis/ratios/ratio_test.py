"""Design-ratio test. For each jar: H/D, zD/H (height of widest point), rim/D, neck/D, foot/D, handle_z/H, rim/foot.
Targets: simple fractions (1/4..2), sqrt2, sqrt3, pi-ratios, phi-ratios.
For each ratio type, the observed mean distance (in %) to the nearest target is compared with random ratios drawn
log-uniform over the same range (20000 draws). A design rule would show ratios closer than chance.
phi checked on its own too: how many ratios fall within 2% of 0.618, 1.618 or 0.382, against chance."""
import json, glob, sys, numpy as np
phi = (1 + 5 ** .5) / 2
T = {'1/4': .25, '1/3': 1/3, '1/2': .5, '2/3': 2/3, '3/4': .75, '1': 1, '4/3': 4/3, '3/2': 1.5, '2': 2,
     'sqrt2': 2**.5, '1/sqrt2': 2**-.5, 'sqrt3': 3**.5, 'pi/4': np.pi/4, '4/pi': 4/np.pi, 'pi/3': np.pi/3, 'pi/2': np.pi/2,
     '1/phi': 1/phi, 'phi': phi, '1/phi^2': 1/phi**2}
tv = np.array(list(T.values())); tn = list(T)
F = [json.load(open(f)) for f in sorted(glob.glob(sys.argv[1] + '/*.json'))]
skip = ('UC15603-hi', 'UC15604-hi', 'UC15606-hi', 'UC14996-hi', 'UC4354-hi', 'UC5408A-hi', 'vase-5-WM', 'RV1-s2', 'RV2-s2', 'RV3-s2', 'UC15607-hi', 'UC4356-lo', 'UC15626-lo')
F = [f for f in F if not f['name'].startswith(skip) and f['H'] > 20]
def near(x):
    d = np.abs(np.log(x[:, None] / tv[None, :])); return d.min(1), d.argmin(1)
R = {'H/D': lambda f: f['H'] / f['D'], 'zD/H': lambda f: f['zD'] / f['H'], 'rim/D': lambda f: f['rim'] / f['D'],
     'neck/D': lambda f: f['neck'] / f['D'], 'foot/D': lambda f: f['foot'] / f['D'], 'handle_z/H': lambda f: f['handle_z'] / f['H'],
     'rim/foot': lambda f: f['rim'] / f['foot']}
rng = np.random.default_rng(1); allobs = []
print(f"{len(F)} jars: " + ' '.join(f['name'] for f in F) + "\n")
print("ratio        n   range        mean % to nearest target  | chance mean %  p(closer by chance)")
for k, fn in R.items():
    x = np.array([fn(f) for f in F]); x = x[np.isfinite(x) & (x > 0)]
    if len(x) < 5: continue
    d, _ = near(x); allobs += list(x)
    lo, hi = np.log(x.min()), np.log(x.max())
    sim = np.array([near(np.exp(rng.uniform(lo, hi, len(x))))[0].mean() for _ in range(20000)])
    print(f"{k:10s} {len(x):3d}  {x.min():.2f}-{x.max():.2f}   {d.mean()*100:6.1f}                    | {sim.mean()*100:6.1f}        {np.mean(sim <= d.mean()):.2f}")
print("\nper jar (value, nearest target, % off):")
for f in F:
    cells = []
    for k, fn in R.items():
        v = fn(f)
        if not np.isfinite(v) or v <= 0: continue
        d, i = near(np.array([v])); cells.append(f"{k} {v:.3f}~{tn[i[0]]} {d[0]*100:.0f}%")
    print(f"  {f['name']:18s} " + ' | '.join(cells))
x = np.array(allobs); pt = np.array([phi, 1/phi, 1/phi**2])
hit = np.mean(np.abs(np.log(x[:, None] / pt)).min(1) < 0.02)
sims = []
for _ in range(5000):
    y = np.concatenate([np.exp(rng.uniform(np.log(np.array(v).min()), np.log(np.array(v).max()), len(v)))
                        for v in [[fn(f) for f in F if np.isfinite(fn(f)) and fn(f) > 0] for fn in R.values()]])
    sims.append(np.mean(np.abs(np.log(y[:, None] / pt)).min(1) < 0.02))
print(f"\nphi: {hit*100:.0f}% of all ratios within 2% of phi, 1/phi or 1/phi^2; chance {np.mean(sims)*100:.0f}% (p {np.mean(np.array(sims) >= hit):.2f})")
