"""Is the dip under the handles a processing artefact (hole filling / interpolation, stitching)?
Filled or interpolated areas have different triangles from measured ones (larger, more regular, or smoother).
For each scan: outer-wall triangles binned by angle from the nearest handle (deg) and height; report mean edge
length and local texture (1 mm high-pass rms) by angle bin, next to the dip depth in the same bins."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import REPO
import sys, json, numpy as np
sys.path.insert(0, REPO)
from stonevessel.extra import frame, cluster
from scipy.spatial import cKDTree
for path in sys.argv[1:]:
    m, hd, zs = frame(path); hs = cluster(hd); v = m.vertices
    r = np.hypot(v[:, 0], v[:, 1]); th = np.degrees(np.arctan2(v[:, 1], v[:, 0])) % 360; z = v[:, 2]
    zb, zt = z.min(), z.max(); H = zt - zb
    key = (np.floor(z) * 1000 + np.floor(th / 2)).astype(int)
    o = np.argsort(key); _, idx = np.unique(key[o], return_index=True); rmax = np.maximum.reduceat(r[o], idx)
    rm = np.empty_like(r); rm[o] = np.repeat(rmax, np.diff(np.r_[idx, len(r)]))
    ok = (r > rm - 1.5) & (z > zb + .15*H) & (z < zt - .15*H)
    dh = np.min([np.abs(((th - h + 180) % 360) - 180) for h in hs], 0) if hs else np.full(len(th), 90.)
    E = m.edges_unique; L = m.edges_unique_length; el = np.zeros(len(v)); cnt = np.zeros(len(v))
    np.add.at(el, E[:, 0], L); np.add.at(el, E[:, 1], L); np.add.at(cnt, E[:, 0], 1); np.add.at(cnt, E[:, 1], 1); el /= np.maximum(cnt, 1)
    # dip: radius relative to the per-height median radius
    zb1 = np.floor(z); med = {k: np.median(r[ok & (zb1 == k)]) for k in np.unique(zb1[ok])}
    dr = np.array([r[i] - med.get(zb1[i], np.nan) for i in np.where(ok)[0]])
    # texture: residual to neighbours' mean radius within 1 mm (arc/height)
    P = np.c_[np.radians(th[ok]) * np.median(r[ok]), z[ok]]; T = cKDTree(P)
    nb = T.query_ball_point(P, 0.6); rr = r[ok]; tex = np.array([rr[i] - rr[q].mean() if len(q) > 3 else np.nan for i, q in enumerate(nb)])
    print(f"\n{path.split('/')[-1]}: handles at {[round(h) for h in hs]}")
    print("deg from handle | points | mean edge mm | point spacing (nn) mm | texture um rms | radius vs ring median um (dip)")
    nn = T.query(P, 2)[0][:, 1]
    for a0, a1 in [(25, 35), (35, 45), (45, 60), (60, 75), (75, 90)]:
        s = (dh[ok] >= a0) & (dh[ok] < a1)
        print(f"  {a0:2d}-{a1:2d}         | {s.sum():6d} | {el[ok][s].mean():.3f}        | {np.median(nn[s]):.3f}                 | {np.nanstd(tex[s])*1e3:5.1f}         | {np.nanmean(dr[s])*1e3:+6.0f}")
