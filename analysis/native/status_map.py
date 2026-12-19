"""Where are the flagged points (Keyence per-vertex Statuses != 0) relative to the handles and the dip zone?
If the dip were made by hole-filling/interpolation, flagged points would crowd into the 25-55 deg flanks."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import ANALYSIS
import sys, io, contextlib, numpy as np, trimesh, tempfile, os
sys.path.insert(0, ANALYSIS + '/native'); from vld2_compat import load
from stonevessel.extra import frame
for p in sys.argv[1:]:
    d = load(p); V = d['V']; St = d['S']; Rd = d['R']
    tmp = tempfile.mktemp(suffix='.stl'); trimesh.Trimesh(V, d['F'], process=False).export(tmp)
    with contextlib.redirect_stdout(io.StringIO()):
        m, hd, zs = frame(tmp)
    os.remove(tmp)
    W0 = np.asarray(m.vertices)
    # same point set, unknown order and pose: PCA start (8 sign choices) + ICP, then nearest-neighbour map
    from scipy.spatial import cKDTree
    tree = cKDTree(W0); a = V - V.mean(0); ea = np.linalg.eigh(np.cov(a.T))[1]; eb = np.linalg.eigh(np.cov((W0 - W0.mean(0)).T))[1]
    best = None
    for sx in (1, -1):
        for sy in (1, -1):
            for sz in (1, -1):
                Rm = eb @ np.diag([sx, sy, sz]) @ ea.T
                if np.linalg.det(Rm) < 0: continue
                tt = W0.mean(0)
                for it in range(30):
                    Y = a[::20] @ Rm.T + tt; dd, ii = tree.query(Y); B = W0[ii]
                    pa = a[::20]; ca, cb = pa.mean(0), B.mean(0)
                    U, s_, Vt = np.linalg.svd((pa - ca).T @ (B - cb)); D = np.diag([1, 1, np.sign(np.linalg.det(Vt.T @ U.T))])
                    Rm = Vt.T @ D @ U.T; tt = cb - Rm @ ca
                e = np.median(dd)
                if best is None or e < best[0]: best = (e, Rm, tt)
    e, Rm, tt = best; W = a @ Rm.T + tt; dd, _ = tree.query(W); err = np.percentile(dd, 99)
    th = np.degrees(np.arctan2(W[:, 1], W[:, 0])) % 360; r = np.hypot(W[:, 0], W[:, 1]); z = W[:, 2]
    hs = sorted({round(h) % 360 for h in (hd or [])})
    dmin = np.min([np.abs((th - h + 180) % 360 - 180) for h in hs], 0) if hs else np.full(len(th), 90.0)
    outer = r > np.percentile(r, 30)
    zone = {'dip 25-55': (dmin > 25) & (dmin < 55), 'ref 70-110': (dmin > 70) & (dmin < 110), 'handle <20': dmin < 20}
    print(f"{p.split('/')[-1]}  (Kabsch err {err*1e3:.1f} um, handles {hs})")
    bits = [1, 2, 8, 32, 64, 128]
    print(f"   {'zone':12s} {'pts':>7s} {'flagged%':>8s} " + ' '.join(f"bit{b:>3d}%" for b in bits) + "  footprint mm")
    for k, msk in zone.items():
        mk = msk & outer
        print(f"   {k:12s} {mk.sum():7d} {np.mean(St[mk] != 0)*100:8.1f} " + ' '.join(f"{np.mean((St[mk] & b) != 0)*100:7.1f}" for b in bits) + f"  {np.median(Rd[mk]):.3f}")
