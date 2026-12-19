"""Does partial inside coverage (Keyence ~30% of interior) inflate the bore-centre offset?
On a well-covered bore, keep only a random arc of the inner wall (180-230 deg, like the Petrie captures) and
refit; compare the offset with the full-coverage value."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import REPO
import sys, numpy as np
sys.path.insert(0, REPO)
from stonevessel.extra import frame, cluster, circ
rng = np.random.default_rng(0)
for path in sys.argv[1:]:
    m, hd, zs = frame(path); hs = cluster(hd); zb, zt = m.bounds[:, 2]; full, part = [], []
    for z in np.arange(zb + 2, zt - 2, 2.0):
        try: s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        except Exception: continue
        if s is None: continue
        v = s.vertices[:, :2]; r = np.hypot(*v.T); th = np.degrees(np.arctan2(v[:, 1], v[:, 0])) % 360
        Ro = np.percentile(r, 95); outer = r > Ro - 1.0; inner = (r < Ro - 1.5) & (r > 0.15 * Ro)
        if inner.sum() < 60 or len(np.unique((th[inner] // 10).astype(int))) < 33: continue
        a = circ(*v[outer].T); b = circ(*v[inner].T); full.append(np.hypot(a[0]-b[0], a[1]-b[1]))
        for _ in range(5):
            s0 = rng.uniform(0, 360); w = rng.uniform(180, 230); keep = inner & (((th - s0) % 360) < w)
            c = circ(*v[keep].T); part.append(np.hypot(a[0]-c[0], a[1]-c[1]))
    print(f"{path.split('/')[-1]:14s} slices {len(full)}: offset full coverage median {np.median(full):.3f} mm | 180-230 deg arc only: median {np.median(part):.3f} mm, 90% {np.percentile(part, 90):.3f} mm")
