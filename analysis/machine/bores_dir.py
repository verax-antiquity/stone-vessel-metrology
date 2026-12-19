"""Bores (insides): which scans captured the inside, and what does it look like?
Per scan, in the extra.py frame: slices every 1 mm. Outer wall = points near the max radius; inner wall = points
clearly inside (r < Ro - 1.5 mm, r > 0.15 Ro). For slices where the inner wall covers >= 180 deg:
circle fits -> inner radius, inner-vs-outer centre offset (mm) and its direction, inner oval, wall thickness and
its variation around the slice. Prints a per-scan summary and the inner profile, looking for steps (a sudden change
in inner radius over 1-2 mm, as stage drilling or a change of tool would leave)."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import REPO
import sys, json, numpy as np
sys.path.insert(0, REPO)
from stonevessel.extra import frame, cluster, circ
out = {}
for path in sys.argv[1:-1]:
    try:
      m, hd, zs = frame(path)
    except Exception as e: print(path, 'fail', e); continue
    hs = cluster(hd); zb, zt = m.bounds[:, 2]; rows = []
    for z in np.arange(zb + 1, zt - 1, 1.0):
        try: s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        except Exception: continue
        if s is None: continue
        v = s.vertices[:, :2]; r = np.hypot(*v.T); th = np.degrees(np.arctan2(v[:, 1], v[:, 0])) % 360
        ok = np.ones(len(r), bool)
        for h in hs: ok &= np.abs(((th - h + 180) % 360) - 180) >= 25
        v, r, th = v[ok], r[ok], th[ok]
        if len(r) < 60: continue
        Ro = np.percentile(r, 95); outer = r > Ro - 1.0; inner = (r < Ro - 1.5) & (r > 0.15 * Ro)
        if outer.sum() < 40 or inner.sum() < 40: continue
        cov = len(np.unique((th[inner] // 10).astype(int)))
        if cov < 18: continue
        try: a = circ(*v[outer].T); b = circ(*v[inner].T)
        except Exception: continue
        # wall thickness around: outer radius minus inner radius, both from the outer centre, in 10 deg bins
        tho = np.arctan2(v[:, 1] - a[1], v[:, 0] - a[0]); ro = np.hypot(v[:, 0] - a[0], v[:, 1] - a[1])
        bins = (np.degrees(tho) % 360 // 10).astype(int); wt = []
        for bi in range(36):
            o_ = ro[(bins == bi) & outer]; i_ = ro[(bins == bi) & inner]
            if len(o_) and len(i_): wt.append(o_.max() - i_.max())
        rows.append(dict(z=float(z - zb), Ro=float(a[2]), Ri=float(b[2]), off=float(np.hypot(a[0]-b[0], a[1]-b[1])),
                         dir=float(np.degrees(np.arctan2(b[1]-a[1], b[0]-a[0])) % 360), oval_i=float(b[3]*1e3), oval_o=float(a[3]*1e3), dir_i=float(b[4]), dir_o=float(a[4]), cov=cov,
                         wall=float(np.median(wt)) if wt else None, wall_rng=float(np.ptp(wt)) if len(wt) > 5 else None))
    n = path.split('/')[-1][:-4]; out[n] = rows
    if not rows: print(f"{n:22s} no inside captured"); continue
    R = np.array([[q['z'], q['Ri'], q['off'], q['oval_i'], q['wall'] or np.nan, q['wall_rng'] or np.nan, q['cov']] for q in rows])
    dRi = np.abs(np.diff(R[:, 1])); steps = [(R[i, 0], dRi[i]) for i in range(len(dRi)) if dRi[i] > 1.0 and abs(R[i+1, 0] - R[i, 0]) <= 1.5]
    print(f"{n:22s} inside on {len(rows)} slices ({R[:,0].min():.0f}-{R[:,0].max():.0f} mm up), coverage median {np.median(R[:,6])*10:.0f} deg |"
          f" centre offset median {np.median(R[:,2]):.2f} mm (range {R[:,2].min():.2f}-{R[:,2].max():.2f}) | inner oval median {np.median(R[:,3]):.0f} um |"
          f" wall {np.nanmedian(R[:,4]):.1f} mm, varies {np.nanmedian(R[:,5]):.2f} mm around | steps >1 mm: {[(round(a,1), round(b,1)) for a, b in steps][:6]}")
    json.dump(out, open(sys.argv[-1], 'w'))
