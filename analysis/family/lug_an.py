"""Handle analysis from stonevessel.lugs outputs: height difference between the two lugs (centroid, peak, top, bottom),
truncation flags, agreement between captures, and lug height as a fraction of jar height."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, glob, numpy as np
S = WORK
cat = {o['accession']: o['catalogue'] for o in json.load(open(S + '/p1225/x/object-index-v1.json'))['objects']}
def catH(j):
    h = [x['value'] for x in cat.get(j, {}).get('dimensions', []) if x['label'] == 'Height']
    return h[0] * (10 if h[0] < 50 else 1) if h else None
rows = {}
print(f"{'scan':22s} H scan/cat | lug A: ang proud wid  zc  lo-hi trunc | lug B ...                     | dz centroid peak top bottom | lug centre / H, from rim / H")
for f in sorted(glob.glob(S + '/lugs/*.json')):
    d = json.load(open(f)); L = d['lugs']; n = d['name']; j = n.split('-')[0]
    if len(L) != 2: print(f"{n:22s} {len(L)} lugs found"); continue
    H = d['zt'] - d['zb']; ch = catH(j)
    s = lambda l: f"{l['angle']:5.0f} {l['proud_mm']:4.1f} {l['width_deg']:3.0f} {l['z_centroid']-d['zb']:5.1f} {l['z_lo']-d['zb']:5.1f}-{l['z_hi']-d['zb']:5.1f} {'T' if l['truncated'] else '.'}"
    a, b = L
    dz = [abs(a[k] - b[k]) for k in ('z_centroid', 'z_peak', 'z_hi', 'z_lo')]
    zc = (a['z_centroid'] + b['z_centroid']) / 2
    rows[n] = dict(jar=j, dz=dz, trunc=a['truncated'] or b['truncated'], frac=(zc - d['zb']) / H, from_rim=(d['zt'] - zc) / H, H=H, catH=ch,
                   full=ch is not None and abs(H - ch) < 0.06 * ch)
    print(f"{n:22s} {H:5.1f}/{ch if ch else '-':>5} | {s(a)} | {s(b)} | {dz[0]:5.1f} {dz[1]:5.1f} {dz[2]:5.1f} {dz[3]:5.1f} | {rows[n]['frac']:.2f}  {rows[n]['from_rim']:.2f}")
clean = {n: r for n, r in rows.items() if not r['trunc']}
print(f"\nheight difference between the two lugs (centroid): all {len(rows)} scans median {np.median([r['dz'][0] for r in rows.values()]):.1f} mm;"
      f" untruncated {len(clean)} median {np.median([r['dz'][0] for r in clean.values()]):.1f} mm,"
      f" bottom-edge difference median {np.median([r['dz'][3] for r in clean.values()]):.1f}, top-edge {np.median([r['dz'][2] for r in clean.values()]):.1f}")
print("\nsame jar, different captures (centroid height difference A-B, signed is not comparable across captures, so unsigned):")
by = {}
for n, r in rows.items(): by.setdefault(r['jar'], []).append((n, r))
for j, v in by.items():
    if len(v) > 1: print(f"  {j:8s} " + ' | '.join(f"{n}: {r['dz'][0]:.1f} mm{' T' if r['trunc'] else ''}" for n, r in v))
print("\nlug height ratios, full-height scans only (scan H within 6% of catalogue H), one per jar:")
seen = {}
for n, r in rows.items():
    if (r['full'] or r['jar'].startswith('Vase')) and r['jar'] not in seen: seen[r['jar']] = (n, r)
fr = []
for j, (n, r) in sorted(seen.items()):
    fr.append(r['frac']); print(f"  {n:22s} H {r['H']:6.1f}  lug centre at {r['frac']:.3f} of height ({r['from_rim']*r['H']:5.1f} mm below rim)")
fr = np.array(fr); print(f"  ratio mean {fr.mean():.3f} sd {fr.std():.3f}; simple fractions near: " + ', '.join(f"{p}/{q}={p/q:.3f}" for q in range(2, 9) for p in range(1, q) if np.gcd(p, q) == 1 and abs(p/q - fr.mean()) < 0.05))
Hs = np.array([seen[j][1]['H'] for j in seen]); dr = np.array([seen[j][1]['from_rim'] * seen[j][1]['H'] for j in seen])
print(f"  correlation of 'mm below rim' with jar height {np.corrcoef(Hs, dr)[0,1]:+.2f}; of ratio with height {np.corrcoef(Hs, fr)[0,1]:+.2f}")
print(f"  spread as ratio (sd/mean) {fr.std()/fr.mean():.3f} vs spread of mm-below-rim (sd/mean) {dr.std()/dr.mean():.3f}")

print("\nall jars, one scan each (most height), only scans whose lugs are not truncated; scans stored upside down are flipped"
      " (lug centre below mid-height AND the jar's widest point above mid-height is not checked, so flips are marked *):")
best = {}
for n, r in rows.items():
    if r['trunc'] or n.startswith('ME'): continue
    j = n if n.startswith('Vase') else r['jar']
    if j not in best or r['H'] > best[j][1]['H']: best[j] = (n, r)
F, Hh = [], []
for j, (n, r) in sorted(best.items()):
    f = r['frac']; fl = f < 0.5; f = 1 - f if fl else f
    F.append(f); Hh.append(r['H'])
    cov = f"scan/catalogue H {r['H']:.0f}/{r['catH']:.0f}" if r['catH'] else f"scan H {r['H']:.0f}"
    print(f"  {n:22s} lug centre at {f:.3f} of scanned height{' *' if fl else ''}   ({cov})")
F = np.array(F); print(f"  mean {F.mean():.3f} sd {F.std():.3f} (n {len(F)}); 2/3 = 0.667, 3/4 = 0.75")
