"""Paper 3 v3: one set of measures on every vessel, from its out-of-round grid (outer radius vs angle x 1 mm slice,
about the fitted axis, handles left out). Vase-2 and Vase-3 use the re-framed grids (paper 1 v2, paper 4 5.8).
Per slice (10-90% of height):
  oval  amplitude of the 2-per-turn term (half its peak-to-peak)
  oor   rms of the radius after removing the mean and the 1-per-turn (centring) term: all out-of-round incl. oval
  rest  rms after also removing the 2-per-turn term (lumpiness)
Per scan: median over slices. Per object: median over its scans. Groups as in modref/compare.py.
Axis-fit failures excluded (as in modref/findings_modref.md): M3, M5, M23-base, R3, R4, UC4649, UC15585, the old Vase-2/-3 frames (*_badaxis), Vase-2B and Vase-3B (= Vase-3),
and any scan whose oval exceeds 3 mm (an axis-fit failure, e.g. flat plates and maceheads). vase-5-WM is a second copy of Vase-5."""
import sys, json, glob, os, numpy as np
import sys as _sys; _sys.path.insert(0, __import__('os').path.abspath(__file__).rsplit('/analysis/', 1)[0])
from stonevessel.paths import ANALYSIS, WORK as S
sys.path.insert(0, ANALYSIS + '/modref')

src = open(ANALYSIS + '/modref/compare.py').read().split('def score')[0]
exec(src)
REV = {'UC6347', 'UC41381', 'UC15682', 'UC26282', 'UC18648', 'UC19201', 'UC7707', 'UC7708', 'UC41211', 'UC6190'}
BAD = {'Vase-2B', 'Vase-3B', 'UC4649'}
def meas(f):
    d = json.load(open(f)); a = np.array(d['ang'], float); P = np.array(d['P'], float); z = np.array(d['z'], float)
    if a.max() > 7: a = np.radians(a)
    if P.shape[0] != len(a): P = P.T
    lo, hi = np.quantile(z, [.1, .9]); O = []
    for j in np.where((z >= lo) & (z <= hi))[0]:
        y = P[:, j]; k = np.isfinite(y)
        if k.sum() < 20: continue
        A = np.c_[np.ones(k.sum()), np.cos(a[k]), np.sin(a[k]), np.cos(2*a[k]), np.sin(2*a[k])]
        c, *_ = np.linalg.lstsq(A, y[k], rcond=None)
        r1 = y[k] - A[:, :3] @ c[:3]; r2 = y[k] - A @ c
        O.append((np.hypot(c[3], c[4]), np.sqrt(np.mean(r1**2)), np.sqrt(np.mean(r2**2))))
    return None if len(O) < 8 else np.median(np.array(O), 0) * 1e3
objs = {}
for f in sorted(glob.glob(S + '/oor/*.json')):
    n = os.path.basename(f)[:-5]
    if n.startswith(('SYN', 'MASK', 'sphere')) or n in BAD or n.startswith('UC15585'): continue
    g = group(n)
    if not g: continue
    if g == 'Petrie':
        k = n.split('-')[0]; k = 'UC41211' if k.startswith('UC41211') else k
        g = 'Petrie Revopoint' if k in REV else 'Petrie Keyence'
    elif g == 'UnchartedX': k = 'Vase-5' if n.lower().startswith('vase-5') else n
    elif n.startswith('MR-'): k = re.match(r'MR-([A-Z]\d+)', n).group(1)
    else: k = n
    try: m = meas(f)
    except Exception: m = None
    if g in ('Machined', 'Replica') and (k in ('M3', 'M5', 'R3', 'R4') or n.startswith('MR-M23-base')): continue
    if m is not None and m[0] < 3000: objs.setdefault((g, k), []).append(m)
G = {}
for (g, k), v in objs.items(): G.setdefault(g, {})[k] = np.median(np.array(v), 0)
L = [__doc__, f"{'group':18s} {'n':>3s} | oval median [range] | out-of-round median [range] | lumpiness median"]
for g in ('UnchartedX', 'Machined', 'Replica', 'Handmade', 'Petrie Keyence', 'Petrie Revopoint'):
    if g not in G: continue
    A = np.array(list(G[g].values()))
    L.append(f"{g:18s} {len(A):3d} | {np.median(A[:,0]):5.0f} [{A[:,0].min():.0f}-{A[:,0].max():.0f}] | "
             f"{np.median(A[:,1]):5.0f} [{A[:,1].min():.0f}-{A[:,1].max():.0f}] | {np.median(A[:,2]):5.0f}")
L.append('UnchartedX per vase (oval / out-of-round / lumpiness, um):')
for k, m in sorted(G['UnchartedX'].items()): L.append(f'  {k:8s} {m[0]:5.1f} {m[1]:6.1f} {m[2]:6.1f}')
print('\n'.join(L)); open('measures.txt', 'w').write('\n'.join(L) + '\n')
json.dump({g: {k: v.tolist() for k, v in d.items()} for g, d in G.items()}, open('measures.json', 'w'), indent=1)
