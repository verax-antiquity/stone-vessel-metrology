"""One table: lathe-like vs vertically-worked signs for every real scan (out-of-round grids).
Signs (each scored 1 = vertical/handle-worked, 0 = lathe-like, - = not testable):
  V1 oval above scanner floor   oval > 40 um (floor 3-26 um on balls and UnchartedX)
  V2 oval locked to handles     long axis within 25 deg of across/along the handle line
  V3 oval follows the bulge     oval vs radius up the jar: r > 0.6 and zero-crossing near Rmin
  V4 flank dip present          mean flank (25-55 deg) minus 90-deg reference < -40 um below handle height
  V5 bore off the outside axis  1-per-turn wall variation > 0.15 mm (wall map, where available)
"""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import ANALYSIS
import sys, json, glob, numpy as np
sys.path.insert(0, ANALYSIS + '/machine'); from flankpass import load, sd, S
wall = {}
for line in open(ANALYSIS + '/machine/wall_an.txt'):
    p = line.split()
    if len(p) > 4 and p[0] != 'jar':
        try: wall[p[0]] = float(p[3])
        except ValueError: pass
names = sorted({f.split('/')[-1][:-5] for f in glob.glob(S + '/oor/*.json')})
skip = ('SYN', 'MASK', 'sphere')
print(f"{'jar':22s} oval_um  V1 V2 V3 V4 V5  vertical-signs")
rows = []
for n in names:
    if n.startswith(skip): continue
    try: a, P, z, hs = load(n)
    except Exception: continue
    ar = np.radians(a); ov = []; ang = []; R = []
    for j in range(P.shape[1]):
        y = P[:, j]; k = np.isfinite(y)
        if k.sum() < 20: continue
        A = np.c_[np.ones(k.sum()), np.cos(ar[k]), np.sin(ar[k]), np.cos(2*ar[k]), np.sin(2*ar[k])]
        c, *_ = np.linalg.lstsq(A, y[k], rcond=None)
        ov.append(np.hypot(c[3], c[4]) * 1e3); ang.append(np.arctan2(c[4], c[3]) / 2); R.append(c[0])
    if len(ov) < 8: continue
    ov, ang, R = map(np.array, (ov, ang, R)); om = np.median(ov)
    V = {}
    V[1] = int(om > 40)
    if len(hs) >= 1 and om > 40:
        m = np.degrees(np.angle(np.mean(np.exp(2j * ang)))/2); d = abs(((m - hs[0]) + 90) % 180 - 90)
        V[2] = int(d < 25 or d > 65)
        al, b = np.polyfit(R, ov, 1); r = np.corrcoef(R, ov)[0, 1]; R0 = -b / al if al else np.nan
        V[3] = int(r > 0.6 and abs(R0 - R.min()) < 0.25 * (R.max() - R.min()))
        dmin = np.min([np.abs(sd(a, h)) for h in hs], 0)
        fl = np.nanmean(P[(dmin > 25) & (dmin < 55)], 0) - np.nanmean(P[(dmin > 70) & (dmin < 110)], 0)
        V[4] = int(np.nanmean(fl) * 1e3 < -40)
    base = n.split('-')[0] if n.startswith('UC') else n
    wk = [k for k in wall if k == n or k.split('-')[0] == base]
    if wk: V[5] = int(wall[wk[0]] > 0.15)
    s = sum(V.values()); t = len(V)
    print(f"{n:22s} {om:7.0f}  " + ' '.join(f"{V.get(i, '-')!s:>2s}" for i in range(1, 6)) + f"   {s}/{t}")
    rows.append((n, om, V))
json.dump([(n, o, V) for n, o, V in rows], open(ANALYSIS + '/machine/lathe_vs_vertical.json', 'w'))
