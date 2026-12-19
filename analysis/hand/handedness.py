"""Is the flank dip deeper on one side of each handle (anticlockwise vs clockwise, seen from the rim)?
A consistent side across jars could point to a right- or left-handed working stroke."""
import json, glob, os, numpy as np
S = os.environ.get('SVM_WORK', 'work')
def side(P, a, edge, sgn):
    d = (sgn * (a - edge)) % (2*np.pi); d = np.degrees(d)
    near = np.nanmean(P[:, (d > 5) & (d < 35)]); far = np.nanmean(P[:, (d > 60) & (d < 100)])
    return (near - far) * 1e3
rows = []
for f in sorted(glob.glob(S + '/oor/*.json')):
    n = os.path.basename(f)[:-5]
    if n.startswith(('MASK', 'SYN')): continue
    d = json.load(open(f)); a = np.array(d['ang'], float); P = np.array([[np.nan if v is None else v for v in r] for r in d['P']], float)
    if P.ndim != 2 or len(a) < 10: continue
    if P.shape[0] == len(a) and P.shape[1] != len(a): P = P.T
    P = P - np.nanmedian(P, 1, keepdims=True)
    g = np.diff(np.r_[a, a[0] + 2*np.pi]); gi = np.where(np.degrees(g) > 30)[0]
    if len(gi) != 2: continue
    ccw, cw = [], []
    for i in gi:
        ccw.append(side(P, a, a[(i+1) % len(a)], +1))   # side after the gap, going anticlockwise
        cw.append(side(P, a, a[i], -1))                 # side before the gap
    rows.append((n, np.mean(ccw), np.mean(cw), [np.sign(x - y) for x, y in zip(ccw, cw)]))
print(f"{'jar':28s} {'ccw dip':>8s} {'cw dip':>8s}  deeper side per handle")
for n, c, w, s in rows:
    print(f"{n:28s} {c:8.0f} {w:8.0f}  " + ' '.join('cw ' if x > 0 else 'ccw' for x in s))
deep = [x for r in rows if r[0][:2] == 'UC' for x in r[3]]
k = sum(x > 0 for x in deep); print(f"\nPetrie handles: cw side deeper {k}/{len(deep)}")
from scipy.stats import binomtest; print('two-sided p =', round(binomtest(k, len(deep)).pvalue, 3))
