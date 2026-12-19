"""Summaries of stonevessel.extra results (checks 1-5)."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, glob, os, sys, io, contextlib, numpy as np
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()):
    import oor_sym as O
    from pair_ovaldip import per_z
E = WORK + '/extra/'
D = {os.path.basename(f)[:-5]: json.load(open(f)) for f in sorted(glob.glob(E + '*.json'))}
grp = lambda n: 'UnchartedX' if n.lower().startswith('vase') else ('ME' if n.startswith('ME') else 'Petrie')

print("1) HANDLE LAYOUT (lugs >1 mm proud)")
print(f"{'scan':24s} n | angle between lugs (2 lugs) or spacing | height of lug centres (mm) | height diff mm")
sep = []
for n, d in D.items():
    L = [l for l in d['lugs'] if l['z_lo'] is not None and l['proud_mm'] > 1.5]
    if len(L) < 2: print(f"{n:24s} {len(L)} | -"); continue
    A = sorted(l['angle'] for l in L); gaps = np.diff(A + [A[0] + 360])
    zc = [(l['z_lo'] + l['z_hi']) / 2 for l in sorted(L, key=lambda l: l['angle'])]
    if len(L) == 2: sep.append((n, abs(180 - gaps[0]), abs(zc[0] - zc[1])))
    print(f"{n:24s} {len(L)} | {' '.join(f'{g:5.1f}' for g in gaps)} | {' '.join(f'{z:5.1f}' for z in zc)} | {max(zc)-min(zc):4.1f}")
if sep:
    s = np.array([x[1] for x in sep]); h = np.array([x[2] for x in sep])
    print(f"two-lug jars: off-opposite median {np.median(s):.1f} deg (range {s.min():.1f}-{s.max():.1f}); height diff median {np.median(h):.1f} mm (range {h.min():.1f}-{h.max():.1f})")

print("\n2) INSIDE vs OUTSIDE (heights where the inner wall goes most of the way round)")
for n, d in D.items():
    R = d['inner']
    if not R: continue
    off = np.array([r['off_mm'] for r in R]); wall = np.array([r['wall'] for r in R])
    oo = np.array([r['oval_o'] for r in R]); oi = np.array([r['oval_i'] for r in R])
    do = np.array([r['dir_o'] for r in R]); di = np.array([r['dir_i'] for r in R])
    dd = np.abs(((do - di) + 90) % 180 - 90)
    print(f"{n:24s} slices {len(R):2d} | inner-outer centre offset median {np.median(off)*1e3:5.0f} um (max {off.max()*1e3:5.0f}) | wall {wall.min():.1f}-{wall.max():.1f} mm"
          f" | oval out {np.median(oo):4.0f} in {np.median(oi):4.0f} um, direction diff median {np.median(dd):3.0f} deg")
print("   (scans not listed: no inner wall captured round most of the circumference)")

print("\n3) RIM AND BASE (plane fit to the top / bottom 1 mm of points; tilt to the jar axis)")
for n, d in D.items():
    r, b = d['rim'], d['base']
    f = lambda x: f"{x['tilt_deg']:5.2f} deg, spread {x['spread_um']:4.0f} um (r {x['radius_mm']:4.1f} mm)" if x else '-'
    print(f"{n:24s} rim {f(r)} | base {f(b)}")

print("\n4) DIP DEPTH vs SIZE")
rows = []
for n, d in D.items():
    if n not in O.out or O.out[n].get('hline') is None: continue
    try: z, C, dp = per_z(n, O.out[n]['hline'])
    except Exception: continue
    rows.append((n, d['Rmax'], d['H'], np.min(dp) * 1e3, np.mean(dp) * 1e3, O.out[n]['oval']))
for r in sorted(rows, key=lambda r: r[1]): print(f"{r[0]:24s} Rmax {r[1]:5.1f} H {r[2]:5.1f} | deepest dip {r[3]:+6.0f} um, mean {r[4]:+5.0f} | oval {r[5]:5.0f} um")
R = np.array([r[1] for r in rows]); dmin = np.array([r[3] for r in rows]); ov = np.array([r[5] for r in rows])
print(f"correlation with radius: deepest dip {np.corrcoef(R, dmin)[0,1]:+.2f}, oval {np.corrcoef(R, ov)[0,1]:+.2f} (n {len(rows)}); relative dip (dip/R) spread {np.std(dmin/R):.1f} um/mm")

print("\n5) OUTLINE SHAPE FAMILIES (r/Rmax vs z/H, rms difference x1000)")
names = [n for n in D if not n.endswith(('lo-pub', 'lo-30deg-pub')) or n.startswith('UC15626-lo-pub') is False]
prof = {}
for n, d in D.items():
    p = np.array([np.nan if x is None else x for x in d['profile']]) / d['Rmax']
    if np.isfinite(p).sum() > 70: prof[n] = p
ks = list(prof)
M = np.full((len(ks), len(ks)), np.nan)
for i, a in enumerate(ks):
    for j, b in enumerate(ks):
        g = np.isfinite(prof[a]) & np.isfinite(prof[b]); g[:10] = g[-10:] = False
        if g.sum() > 50:
            M[i, j] = min(np.sqrt(np.mean((prof[a][g] - prof[b][g])**2)), np.sqrt(np.mean((prof[a][g] - prof[b][g][::-1][::-1])**2)))
base = lambda n: n.split('-')[0]
for i, a in enumerate(ks):
    o = [(M[i, j], ks[j]) for j in range(len(ks)) if base(ks[j]) != base(a) and np.isfinite(M[i, j])]
    same = [M[i, j] for j in range(len(ks)) if base(ks[j]) == base(a) and j != i and np.isfinite(M[i, j])]
    if not o: continue
    o.sort(); print(f"{a:24s} nearest other jar {o[0][1]:22s} {o[0][0]*1e3:5.1f} | 2nd {o[1][1]:22s} {o[1][0]*1e3:5.1f}" + (f" | own other scan {min(same)*1e3:5.1f}" if same else ''))
