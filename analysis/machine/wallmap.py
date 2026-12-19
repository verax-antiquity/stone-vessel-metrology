"""Wall-thickness map. Per 1 mm slice where the inside was captured: outer and inner wall points, angle measured from
the OUTER circle centre, in 5 deg bins: thickness = outer radius - inner radius (90th percentile of each in the bin).
Handle zones (+-25 deg) are left out. Saves z, angle bins, thickness grid and handle angles."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import REPO
import sys, json, numpy as np
sys.path.insert(0, REPO)
from stonevessel.extra import frame, cluster, circ
path, out = sys.argv[1], sys.argv[2]
m, hd, zs = frame(path); hs = cluster(hd); zb, zt = m.bounds[:, 2]
Z, G = [], []
for z in np.arange(zb + 1, zt - 1, 1.0):
    try: s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    except Exception: continue
    if s is None: continue
    v = s.vertices[:, :2]; r = np.hypot(*v.T); th = np.degrees(np.arctan2(v[:, 1], v[:, 0])) % 360
    ok = np.ones(len(r), bool)
    for h in hs: ok &= np.abs(((th - h + 180) % 360) - 180) >= 25
    v, r = v[ok], r[ok]
    if len(r) < 60: continue
    Ro = np.percentile(r, 95); outer = r > Ro - 1.0; inner = (r < Ro - 1.5) & (r > 0.15 * Ro)
    if outer.sum() < 40 or inner.sum() < 40: continue
    try: a = circ(*v[outer].T)
    except Exception: continue
    t = np.degrees(np.arctan2(v[:, 1] - a[1], v[:, 0] - a[0])) % 360; rr = np.hypot(v[:, 0] - a[0], v[:, 1] - a[1])
    b = (t // 5).astype(int); row = np.full(72, np.nan)
    for i in range(72):
        o_ = rr[(b == i) & outer]; n_ = rr[(b == i) & inner]
        if len(o_) > 2 and len(n_) > 2: row[i] = np.percentile(o_, 90) - np.percentile(n_, 90)
    if np.isfinite(row).sum() >= 24: Z.append(float(z - zb)); G.append(row.tolist())
json.dump(dict(name=path.split('/')[-1][:-4], z=Z, ang=list(range(0, 360, 5)), T=G, handles=hs), open(out, 'w'))
print(path.split('/')[-1], len(Z), 'slices')
