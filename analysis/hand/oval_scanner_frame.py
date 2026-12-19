"""Do the ovals point the same way in the file's own (scanner) frame?
If the scanner made them, vessels scanned on one scanner should share a direction.
For each vessel: find the axis, take the oval direction from its radius grid, rotate it back to the file frame."""
import sys, os, json, glob, numpy as np, trimesh
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', '..'))
from stonevessel.axis import find_axis, _rotation_to_z
S = os.environ.get('SVM_WORK', 'work')
def oval(n):
    d = json.load(open(f'{S}/oor/{n}.json')); a = np.array(d['ang'], float)
    P = np.array([[np.nan if v is None else v for v in r] for r in d['P']], float)
    if P.shape[0] == len(a) and P.shape[1] != len(a): P = P.T
    c = []
    for r in P:
        k = np.isfinite(r)
        if k.sum() < 20: continue
        X = np.c_[np.ones(k.sum()), np.cos(2*a[k]), np.sin(2*a[k])]
        _, p, q = np.linalg.lstsq(X, r[k], rcond=None)[0]; c.append(p + 1j*q)
    m = np.mean(c); return abs(m)*1e3, np.angle(m)/2
groups = {'UnchartedX': [('Vase', 'x/all/Vase.stl'), ('Vase-1', 'x/all/Vase-1.stl'), ('Vase-5', 'x/all/Vase-5.stl')]}
import re
skip = {'MR-M17', 'MR-M21', 'MR-M28', 'MR-M3', 'MR-M5'}   # handmade, or axis failures
mach = [os.path.basename(f)[:-4] for f in sorted(glob.glob(f'{S}/modref/pub/MR-M*.stl'))]
mach = [n for n in mach if re.fullmatch(r'MR-M\d+', n) and n not in skip]
groups['Modern machined'] = [(n, f'newsm/{n}.stl' if os.path.exists(f'{S}/newsm/{n}.stl') else f'modref/pub/{n}.stl') for n in mach]
for g, items in groups.items():
    print(f'\n== {g}'); print(f"{'vessel':22s} {'oval um':>8s} {'axis in file':>22s} {'oval az deg':>11s}")
    zs = []
    for n, f in items:
        if not os.path.exists(f'{S}/oor/{n}.json') or not os.path.exists(f'{S}/{f}'): continue
        amp, phi = oval(n)
        m = trimesh.load(f'{S}/{f}'); _, ax = find_axis(m)
        R = _rotation_to_z(ax)[:3, :3]; v = R.T @ np.array([np.cos(phi), np.sin(phi), 0])
        az = np.degrees(np.arctan2(v[1], v[0])) % 180
        print(f'{n:22s} {amp:8.0f}   ({ax[0]:+.2f},{ax[1]:+.2f},{ax[2]:+.2f})   {az:9.0f}', flush=True)
        if abs(ax[2]) > 0.9: zs.append(az)
    if len(zs) > 1:
        Rc = abs(np.mean(np.exp(2j*np.radians(zs)))); print(f'direction clustering (axis near file z only, n={len(zs)}): {Rc:.2f}  (1 = all same, ~{1/np.sqrt(len(zs)):.2f} expected by chance)')
