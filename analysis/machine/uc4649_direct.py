"""UC4649 (squat diorite, one handle broken): the standard axis fit fails (radius 18-36 mm in one slice).
Direct check: PCA axis (shortest extent), slice, robust circle fit on the outer points away from
the handles, report radius spread, oval and centre path."""
import sys, numpy as np, trimesh
m = trimesh.load(sys.argv[1]); V = m.vertices - m.vertices.mean(0)
w, E = np.linalg.eigh(np.cov(V.T)); ax = E[:, 0]          # smallest variance = jar axis for a squat jar
e1 = np.cross(ax, [1, 0, 0] if abs(ax[0]) < .9 else [0, 1, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
h = V @ ax; x, y = V @ e1, V @ e2
print('height range', round(np.ptp(h), 1), 'mm')
def circ(x, y):
    A = np.c_[2*x, 2*y, np.ones_like(x)]; c, *_ = np.linalg.lstsq(A, x**2 + y**2, rcond=None)
    return c[0], c[1], np.sqrt(c[2] + c[0]**2 + c[1]**2)
for z0 in np.linspace(h.min() + 0.2*np.ptp(h), h.max() - 0.2*np.ptp(h), 7):
    b = np.abs(h - z0) < 0.25; xs, ys = x[b], y[b]
    r0 = np.hypot(xs, ys); o = r0 > np.percentile(r0, 50)        # outer half
    for _ in range(3):
        cx, cy, R = circ(xs[o], ys[o]); rr = np.hypot(xs - cx, ys - cy); o = np.abs(rr - R) < 1.0
    th = np.arctan2(ys - cy, xs - cx); k = o
    A = np.c_[np.ones(k.sum()), np.cos(2*th[k]), np.sin(2*th[k])]; c, *_ = np.linalg.lstsq(A, rr[k], rcond=None)
    print(f"h {z0:+6.1f}: R {R:5.2f} mm  centre ({cx:+.2f},{cy:+.2f})  oval {np.hypot(c[1], c[2])*1e3:5.0f} um  "
          f"rms about circle {np.std(rr[k]-A@c)*1e3:4.0f} um  points {k.sum()} of {b.sum()}")
