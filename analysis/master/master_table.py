"""One clean results table, one row per jar (the capture covering the most height), damage masked.
Columns: source/scanner, material, scanned height, max diameter, damaged area, oval, dip by the handles, fine bumps,
repeat-scan match of the fine bumps (where a 2nd capture exists), handle level difference (untruncated only),
handle height ratio, rim / base tilt, vertical run of shape errors (Lz), and a scanner-limit flag."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK, ANALYSIS
import json, glob, os, sys, io, contextlib, numpy as np
sys.path.insert(0, ANALYSIS + '/damage'); sys.path.insert(0, ANALYSIS + '/oor')
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()):
    from damage import damage, precision, S
SC = WORK
cat = {o['accession']: o['catalogue'] for o in json.load(open(SC + '/p1225/x/object-index-v1.json'))['objects']}
# Petrie-1225: material only where the scan's own QA/object files state one (UCL catalogue not machine-readable)
for _j, _m in {'UC41381': 'Quartz-rich diorite (scan QA file)', 'UC6190': 'Anorthosite gneiss (scan QA file)'}.items():
    cat.setdefault(_j, {})['material'] = _m
fp = {n: m for n, m in json.load(open(ANALYSIS + '/machine/fingerprint.json'))}
repeat = {'UC14996': 0.40, 'UC15603': 0.07, 'UC15604': 0.05, 'UC15606': 0.36, 'UC5408A': -0.05, 'UC4354': 0.13,
          'UC15626': 0.46, 'UC15607': 0.76, 'UC4356': 0.67, 'Vase-5': 0.31}          # masked_remainder.txt
def jar(n): return n if n.startswith(('Vase', 'vase')) and not n.startswith('vase-5') else ('Vase-5' if n.startswith('vase-5') else n.split('-')[0])
def scanner(n):
    if n.startswith(('Vase', 'vase')): return 'UnchartedX (struct. light)'
    if n.startswith('ME'): return 'Maximus Energy'
    j = n.split('-')[0]
    return 'Petrie-0525 Keyence' if j in cat and 'dimensions' in cat[j] else 'Petrie-1225 Revopoint'
def dip(a, P, mask):
    gaps = np.diff(np.r_[np.sort(a % (2*np.pi)), np.sort(a % (2*np.pi))[0] + 2*np.pi]); s = np.sort(a % (2*np.pi))
    big = np.argsort(gaps)[-2:]; 
    if np.sort(gaps)[-2] < np.radians(30): return None
    hc = [(s[i] + gaps[i]/2) % (2*np.pi) for i in big]
    d = np.min([np.abs(((a - h + np.pi) % (2*np.pi)) - np.pi) for h in hc], 0)
    Q = np.where(mask, np.nan, P); Q = Q - np.nanmean(Q, 0)
    return float((np.nanmean(Q[(d > np.radians(25)) & (d < np.radians(45))]) - np.nanmean(Q[d > np.radians(70)])) * 1e3)
best = {}
for f in glob.glob(S + '*.json'):
    n = os.path.basename(f)[:-5]
    if n.startswith(('MASK', 'SYN')) or n.endswith(('B', 'F')) or 'UC1558' in n: continue
    j = jar(n); d = json.load(open(f)); h = max(d['z']) - min(d['z'])
    if j not in best or h > best[j][1]: best[j] = (n, h)
lugs = {}
for f in glob.glob(SC + '/lugs/*.json'):
    d = json.load(open(f))
    if len(d['lugs']) == 2 and not any(l['truncated'] for l in d['lugs']):
        H = d['zt'] - d['zb']; zc = np.mean([l['z_centroid'] for l in d['lugs']]); fr = (zc - d['zb']) / H
        lugs.setdefault(jar(d['name']), (abs(d['lugs'][0]['z_centroid'] - d['lugs'][1]['z_centroid']), max(fr, 1 - fr)))
ex = {json.load(open(f))['name']: json.load(open(f)) for f in glob.glob(SC + '/extra/*.json')}
hdr = ["jar", "scan used", "scanner", "material", "body height analysed mm", "Dmax mm", "damaged %", "oval um", "dip um", "fine bumps um",
       "repeat match", "handle level diff mm", "handle ht ratio", "rim tilt deg", "base tilt deg", "Lz mm", "oval vs scanner limit"]
rows = []
for j, (n, h) in sorted(best.items()):
    z, a, P, E, s, D = damage(n); bad = D['chips'] | D['bumps']; p = precision(z, a, P, bad); fin = np.isfinite(P)
    e = ex.get(n) or next((v for k, v in ex.items() if jar(k) == j), None)
    mat = cat.get(j, {}).get('material', '')
    dmax = 2 * e['Rmax'] if e else 2 * np.nanmax(np.nanmedian(P, 0))
    lim = 'at limit (<40 um)' if p['oval_um'] < 40 else 'above'
    rim = e['rim']['tilt_deg'] if e and e.get('rim') else None; base = e['base']['tilt_deg'] if e and e.get('base') else None
    L = lugs.get(j); dp = dip(a, P, bad)
    rows.append([j, n, scanner(n), mat, f"{h:.0f}", f"{dmax:.0f}", f"{100*bad.sum()/fin.sum():.1f}", f"{p['oval_um']:.0f}",
                 '' if dp is None else f"{dp:+.0f}", f"{p['fine_um']:.0f}", '' if j not in repeat else f"{repeat[j]:+.2f}",
                 '' if L is None else f"{L[0]:.1f}", '' if L is None else f"{L[1]:.2f}",
                 '' if rim is None else f"{rim:.1f}", '' if base is None else f"{base:.1f}",
                 f"{fp[n]['Lz']:.0f}" if n in fp else '', lim])
import csv
with open(ANALYSIS + '/master/master_table.csv', 'w', newline='') as fh:
    w = csv.writer(fh); w.writerow(hdr); w.writerows(rows)
with open(ANALYSIS + '/master/master_table.md', 'w') as fh:
    fh.write("| " + " | ".join(hdr) + " |\n|" + "---|" * len(hdr) + "\n")
    for r in rows: fh.write("| " + " | ".join(r) + " |\n")
for r in rows: print(' | '.join(r))
