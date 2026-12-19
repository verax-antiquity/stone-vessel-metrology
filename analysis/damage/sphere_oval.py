"""Keyence reference-sphere scans: does the scanner/processing put an oval (2-per-turn) shape into a round object?
Fit a sphere; per height slice, fit circle + cos2/sin2 oval to the radial residual. Report oval amplitude."""
import sys, numpy as np, trimesh
for p in sys.argv[1:]:
    m = trimesh.load(p, force='mesh'); v = m.vertices
    A = np.c_[2*v, np.ones(len(v))]; c = np.linalg.lstsq(A, (v**2).sum(1), rcond=None)[0]; R = np.sqrt(c[3] + (c[:3]**2).sum())
    if R > 100: v = v * 25.4 / 1; A = np.c_[2*v, np.ones(len(v))]; c = np.linalg.lstsq(A, (v**2).sum(1), rcond=None)[0]; R = np.sqrt(c[3] + (c[:3]**2).sum())
    w = v - c[:3]; e = np.linalg.norm(w, axis=1) - R
    print(f"{p.split('/')[-1]}: R {R:.3f} mm, sphere-fit rms {e.std()*1e3:.1f} um, points {len(v)}")
    for ax in range(3):                       # slice along each axis, since the scan direction is unknown
        q = np.roll(w, -ax, 1); out = []
        for z0 in np.linspace(-0.7*R, 0.7*R, 15):
            s = np.abs(q[:, 2] - z0) < 0.25
            if s.sum() < 200: continue
            th = np.arctan2(q[s, 1], q[s, 0]); rr = np.hypot(q[s, 0], q[s, 1])
            M = np.c_[np.ones_like(th), np.cos(th), np.sin(th), np.cos(2*th), np.sin(2*th)]; k = np.linalg.lstsq(M, rr, rcond=None)[0]
            cov = len(np.unique((np.degrees(th) // 10).astype(int)))
            out.append((np.hypot(k[3], k[4])*1e3, cov))
        if out:
            o = np.array(out); print(f"   slices along axis {ax}: oval amplitude median {np.median(o[:,0]):.1f} um, max {o[:,0].max():.1f} um (angular coverage median {np.median(o[:,1]):.0f}/36 bins)")
