"""Vase-2 measured directly in its own scan frame (already aligned: slice centres stable to 0.15 mm).
Axis: line fitted through slice centres (body, below the handles). Per slice: circle fit, oval (k=2),
rms after centre+oval, and peak-to-peak residual. Handles excluded by height (z 0.58-0.80 of height)."""
import trimesh, numpy as np, sys
m = trimesh.load(sys.argv[1]); z0, z1 = m.bounds[:, 2]; H = z1 - z0
Z = z0 + H * np.r_[np.linspace(0.04, 0.56, 27), np.linspace(0.81, 0.88, 4)]
C = []; rows = []
for z in Z:
    s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if s is None: continue
    p = s.vertices[:, :2]
    A = np.c_[p, np.ones(len(p))]; c, *_ = np.linalg.lstsq(A, (p**2).sum(1), rcond=None)
    cx, cy = c[0]/2, c[1]/2; R = np.sqrt(c[2] + cx**2 + cy**2)
    r = np.hypot(p[:, 0]-cx, p[:, 1]-cy); keep = r > R - 2.0          # outer wall only
    p = p[keep]; th = np.arctan2(p[:, 1]-cy, p[:, 0]-cx); r = r[keep]
    B = np.c_[np.ones(len(r)), np.cos(th), np.sin(th), np.cos(2*th), np.sin(2*th)]
    k, *_ = np.linalg.lstsq(B, r, rcond=None); res = r - B @ k
    cov = len(np.unique((np.degrees(th) // 5).astype(int))) / 72
    C.append((z, cx + k[1], cy + k[2]))
    rows.append((z - z0, k[0], np.hypot(k[3], k[4]) * 1e3, res.std() * 1e3, np.ptp(res) * 1e3, cov))
C = np.array(C); body = C[:, 0] < z0 + 0.56 * H
fx = np.polyfit(C[body, 0], C[body, 1], 1); fy = np.polyfit(C[body, 0], C[body, 2], 1)
tilt = np.degrees(np.arctan(np.hypot(fx[0], fy[0])))
dev = np.hypot(C[:, 1] - np.polyval(fx, C[:, 0]), C[:, 2] - np.polyval(fy, C[:, 0])) * 1e3
print(f"axis tilt from scan z: {tilt:.2f} deg; slice-centre scatter about the axis: median {np.median(dev):.0f} um, max {dev.max():.0f} um")
print(" z mm    R mm   oval um  rms um  p-p um  coverage")
for r in rows: print(f"{r[0]:5.1f} {r[1]:7.2f} {r[2]:8.0f} {r[3]:7.0f} {r[4]:7.0f}  {r[5]:.2f}")
b = np.array([r for r in rows if r[0] < 0.56 * H])
print(f"\nbody (below handles): oval median {np.median(b[:, 2]):.0f} um (range {b[:, 2].min():.0f}-{b[:, 2].max():.0f}), rms median {np.median(b[:, 3]):.0f} um")
