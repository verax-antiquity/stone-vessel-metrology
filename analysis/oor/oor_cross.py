import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, numpy as np
D = json.load(open(WORK + '/oor_an.json'))
R1225 = {'UC15682','UC18648','UC19201','UC26282','UC41381','UC6347'}
def batch(n):
    if n.startswith(('SYN','MASK')): return 'control'
    if n.startswith('ME'): return 'ME'
    if n.lower().startswith('vase'): return 'UnchartedX'
    if n in R1225: return 'Revopoint'
    return 'Keyence'
g = np.radians(np.arange(0, 360, 3.0))
def grid(n):
    a = np.array(D[n]['a']) % (2*np.pi); p = np.array(D[n]['pat']); o = np.argsort(a); a, p = a[o], p[o]
    v = np.interp(g, a, p, period=2*np.pi)
    # mark gaps (no data within 6 deg) as missing
    d = np.min(np.abs(((g[:, None] - a[None]) + np.pi) % (2*np.pi) - np.pi), axis=1)
    v[d > np.radians(6)] = np.nan; return v
G = {n: grid(n) for n in D}
def corr(x, y):
    ok = np.isfinite(x) & np.isfinite(y)
    if ok.sum() < 30: return np.nan
    x, y = x[ok] - x[ok].mean(), y[ok] - y[ok].mean(); return x @ y / np.sqrt((x @ x) * (y @ y))
def best(x, y):  # any rotation, either handedness not allowed (scans not mirrored)
    c = [corr(x, np.roll(y, s)) for s in range(len(g))]; i = int(np.nanargmax(c)); return c[i], i*3
pairs = [('UC14996-hi-pub','UC14996-lo-pub'),('UC15603-hi-pub','UC15603-lo-pub'),('UC15604-hi-pub','UC15604-lo-pub'),('UC15606-hi-pub','UC15606-lo-pub'),('Vase-5','vase-5-WM')]
print('same jar, two scans: best match over rotation (rotation deg), match with NO rotation')
for a, b in pairs:
    if a in G and b in G: c, r = best(G[a], G[b]); print(f'  {a:16s} {b:16s} {c:+.2f} ({r:3d})   no-rot {corr(G[a], G[b]):+.2f}')
same = {frozenset(p) for p in pairs}
names = [n for n in G if not n.endswith('-pub') or n.endswith('hi-pub')]   # one scan per jar
names = [n for n in names if n != 'vase-5-WM']
res = {}
for i, a in enumerate(names):
    for b in names[i+1:]:
        ba, bb = batch(a), batch(b)
        k = ba if ba == bb else ('cross-real' if 'control' not in (ba, bb) else 'cross-control')
        c, _ = best(G[a], G[b]); c0 = corr(G[a], G[b])
        if np.isfinite(c): res.setdefault(k, []).append((c, c0))
print('different jars: mean best-rotation match, mean NO-rotation match (scanner-fixed direction test)')
for k, v in sorted(res.items()):
    v = np.array(v); print(f'  {k:14s} n {len(v):3d}  best {v[:,0].mean():.2f}  no-rot {np.nanmean(v[:,1]):+.2f}  |no-rot| {np.nanmean(abs(v[:,1])):.2f}')
