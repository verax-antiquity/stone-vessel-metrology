"""UC41211: is the oval tied to the inner/outer shell join?
Split the (shrunk) Publish mesh into connected pieces, keep the two largest (exterior, interior), put them in the
bowl frame (shortest principal axis of the whole mesh), then per 1 mm slice fit circle + oval to the EXTERIOR
shell alone and to the interior alone. Also map where the exterior has no data (scan gaps) round the rim."""
import sys, numpy as np, trimesh
m = trimesh.load(sys.argv[1])
parts = sorted(m.split(only_watertight=False), key=lambda p: len(p.faces), reverse=True)
print('pieces', len(parts), 'largest faces', [len(p.faces) for p in parts[:4]])
v = m.vertices - m.vertices.mean(0); w, E = np.linalg.eigh(np.cov(v.T)); ax = E[:, 0]
e1 = np.cross(ax, [1, 0, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1); c0 = m.vertices.mean(0)
def frame(p):
    q = p.vertices - c0; return q @ e1, q @ e2, q @ ax
X = [frame(p) for p in parts[:2]]
r_mean = [np.hypot(x, y).mean() for x, y, _ in X]; ext = int(np.argmax(r_mean))
print('exterior piece', ext, 'mean radius', [round(r, 1) for r in r_mean])
def circ(x, y):
    A = np.c_[2*x, 2*y, np.ones_like(x)]; c, *_ = np.linalg.lstsq(A, x**2 + y**2, rcond=None)
    return c[0], c[1], np.sqrt(c[2] + c[0]**2 + c[1]**2)
for name, (x, y, h) in (('exterior', X[ext]), ('interior', X[1-ext])):
    print(name, 'height', round(h.min(), 1), round(h.max(), 1))
    for z0 in np.linspace(h.min() + 0.15*np.ptp(h), h.max() - 0.1*np.ptp(h), 7):
        b = np.abs(h - z0) < 0.5
        if b.sum() < 500: continue
        cx, cy, R = circ(x[b], y[b]); th = np.arctan2(y[b]-cy, x[b]-cx); rr = np.hypot(x[b]-cx, y[b]-cy)
        k = np.abs(rr - R) < 3
        A = np.c_[np.ones(k.sum()), np.cos(2*th[k]), np.sin(2*th[k])]; c, *_ = np.linalg.lstsq(A, rr[k], rcond=None)
        hist = np.histogram(np.degrees(th[k]) % 360, 36, (0, 360))[0]; gaps = np.where(hist < 0.15*np.median(hist))[0]*10
        print(f"  h {z0:+6.1f}: R {R:6.2f}  oval {np.hypot(c[1],c[2])*1e3:5.0f} um  long axis {np.degrees(np.arctan2(c[2],c[1]))/2%180:4.0f} deg  "
              f"empty 10-deg bins: {list(gaps) if len(gaps) else 'none'}")
