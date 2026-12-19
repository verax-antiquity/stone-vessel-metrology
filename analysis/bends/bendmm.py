import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, glob, numpy as np
D = {}
for f in glob.glob(WORK + '/bf_a?.json')+glob.glob(WORK + '/bj/*.json'): D.update(json.load(open(f)))
R1225 = {'UC15682','UC18648','UC19201','UC26282','UC41381','UC6347'}
def batch(n):
    if n.startswith(('SYN','MASK')): return 'control'
    if n.startswith('ME'): return 'ME'
    if n.lower().startswith('vase'): return 'UnchartedX'
    if n in R1225: return 'Revopoint'
    return 'Keyence'
skip = {'Vase-2','Vase-3','UC14996-lo','UC15604-lo','UC15606-lo'}  # broken, or duplicate of -pub
W = {}
for n, d in D.items():
    if n in skip: continue
    z = np.array(d['z']); W[n] = (z - z.min(), np.array(d['x']) + 1j*np.array(d['y']))
def sim_mm(a, b):
    za, wa = W[a]; zb, wb = W[b]; top = min(za.max(), zb.max())
    if top < 20: return None
    g = np.arange(0, top, 0.5)
    A = np.interp(g, za, wa.real) + 1j*np.interp(g, za, wa.imag); B = np.interp(g, zb, wb.real) + 1j*np.interp(g, zb, wb.imag)
    for v in (A, B):  # remove line over the shared range, so only shape compares
        M = np.c_[np.ones_like(g), g]; v -= M @ np.linalg.lstsq(M, v, rcond=None)[0]
    return abs(np.vdot(A, B)) / np.linalg.norm(A) / np.linalg.norm(B)
def sim_norm(a, b):
    t = np.linspace(0, 1, 101); r = []
    for n in (a, b):
        z, w = W[n]; s = z / z.max(); r.append(np.interp(t, s, w.real) + 1j*np.interp(t, s, w.imag))
    return abs(np.vdot(*r)) / np.linalg.norm(r[0]) / np.linalg.norm(r[1])
names = sorted(W); B = {n: batch(n) for n in names}
pairs = {'UC14996-hi-pub':'UC14996-lo-pub','UC15603-hi-pub':'UC15603-lo-pub','UC15604-hi-pub':'UC15604-lo-pub','UC15606-hi-pub':'UC15606-lo-pub'}
same = {frozenset(p) for p in pairs.items()} | {frozenset(('Vase-5','vase-5-WM'))}
res = {}
for i, a in enumerate(names):
    for b in names[i+1:]:
        if frozenset((a, b)) in same: continue
        k = (B[a], B[b]) if B[a] == B[b] else ('cross', 'real' if 'control' not in (B[a], B[b]) else 'ctl')
        sm = sim_mm(a, b)
        if sm is None: continue
        res.setdefault(k, []).append((sm, sim_norm(a, b)))
print(f"{'group':28s} n   by-mm  by-height-fraction")
for k, v in sorted(res.items()):
    v = np.array(v); print(f"{'/'.join(k):28s} {len(v):3d}  {v[:,0].mean():.2f}   {v[:,1].mean():.2f}")
print('same jar, two scans (by mm):', {a: round(sim_mm(a, b), 2) for a, b in pairs.items()})
print('heights mm:', {n: round(float(W[n][0].max())) for n in names if B[n] != 'control'})
