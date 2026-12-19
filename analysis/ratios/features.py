"""Main dimensions of a jar for the design-ratio test, in the extra.py frame (axis = z, base at z min).
Per 0.5 mm height: median radius over angles away from the handles (+-30 deg), from mesh sections.
Reports total height H, max diameter D and its height, rim (top) outer diameter, narrowest neck above the
widest point, foot diameter (1 mm above base), handle height (from the handle angles' extra radius)."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import REPO
import sys, json, numpy as np
sys.path.insert(0, REPO)
from stonevessel.extra import frame, cluster
path, out = sys.argv[1], sys.argv[2]
m, hd, zs = frame(path); hs = cluster(hd); zb, zt = m.bounds[:, 2]; H = zt - zb
rows = []
for z in np.arange(zb + 0.5, zt - 0.25, 0.5):
    try: s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    except Exception: continue
    if s is None: continue
    v = s.vertices[:, :2]; r = np.hypot(*v.T); th = np.degrees(np.arctan2(v[:, 1], v[:, 0])) % 360
    near = np.zeros(len(r), bool)
    for h in hs: near |= np.abs(((th - h + 180) % 360) - 180) < 30
    if (~near).sum() < 30: continue
    Ro = np.percentile(r[~near], 90)          # outer wall (ignores interior points)
    Rh = np.percentile(r[near], 98) if near.sum() > 10 else np.nan
    rows.append((z - zb, Ro, Rh))
R = np.array(rows); z, Ro, Rh = R.T
i = int(np.argmax(Ro)); D = 2 * Ro[i]
top = z > z.max() - 1.5; rim = 2 * np.median(Ro[top])
above = z > z[i]; neck = 2 * Ro[above].min() if above.sum() > 3 else np.nan
foot = 2 * np.median(Ro[z < 1.5])
ex = Rh - Ro; hz = np.nan
if np.isfinite(ex).sum() > 5 and np.nanmax(ex) > 2:
    w = np.clip(np.nan_to_num(ex) - 1.0, 0, None); hz = float((w * z).sum() / w.sum())
res = dict(name=path.split('/')[-1][:-4], H=float(H), D=float(D), zD=float(z[i]), rim=float(rim), neck=float(neck),
           foot=float(foot), handle_z=hz, n_handles=len(hs))
json.dump(res, open(out, 'w')); print(res)
