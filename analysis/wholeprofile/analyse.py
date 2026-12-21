"""Can one 2D tracing template reproduce the WHOLE outer outline (foot, body, shoulder, neck, lip), and what
changes at the handles?
1. Body template: median of the outlines away from the handles. How alike are the outlines all round
   (after a small in/out shift)? If alike, one template swept round makes them all.
2. Tightest concave curves (where a tool tip of radius rho cannot follow): curvature along the outline.
3. Error of a tracer with tool tip radius rho: material left = morphological closing of the section by a
   disc of radius rho (a round tip cannot reach into a concave corner tighter than itself).
4. Handle template: the outline through the handle, and where it differs from the body template."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, sys, numpy as np
from scipy.ndimage import binary_closing, distance_transform_edt, gaussian_filter1d
from scipy.spatial import cKDTree
name = sys.argv[1]; D = json.load(open(f'{_A}/wholeprofile/outline_{name}.json'))
ex = np.array(D['excess']); phi = np.degrees(D['all_phi'])

def to_z(Q, zg):
    Q = np.asarray(Q); return np.interp(zg, Q[:, 1], Q[:, 0]) if np.all(np.diff(Q[:, 1]) > 0) else None

# 1. body outlines alike?  Each outline is fitted to a common outline with a small shift (dr, dz) and tilt, which
# absorbs axis-finding error; what is left is shape difference, by region.
from scipy.optimize import least_squares
B = [np.asarray(q) for q in D['body']]
ref = B[len(B)//2]
dense = lambda Q: np.vstack([np.linspace(Q[i], Q[i+1], 21)[:-1] for i in range(len(Q)-1)])   # 0.01 mm spacing
tree = cKDTree(dense(ref))
def align(q):
    c = q.mean(0)
    def f(x):
        a = np.radians(x[2]); Rm = np.array([[np.cos(a), -np.sin(a)], [np.sin(a), np.cos(a)]])
        return (q - c) @ Rm.T + c + x[:2]
    x = least_squares(lambda x: tree.query(f(x))[0], [0, 0, 0], loss='soft_l1', f_scale=0.05).x
    return f(x), x
REG = dict(rim=(-8, 0.5), neck=(-30, -8), body=(-110, -50), foot=(-121, -110))
rows = []; prm = []
for q in B:
    qa, x = align(q); dd = tree.query(qa)[0]; z = q[:, 1]; prm.append(x)
    rows.append([np.sqrt(np.mean(dd[(z > a) & (z < b)]**2)) * 1e3 for a, b in REG.values()])
rows = np.array(rows); shp = rows.tolist(); prm = np.array(prm)
print(f"1. {len(B)} outlines >= 40 deg from the handles, each fitted to a common outline (shift + tilt). Shape left, rms um:")
for k, (n_) in enumerate(REG): print(f"   {n_:5s} median {np.median(rows[:,k]):5.0f}   90% {np.percentile(rows[:,k],90):5.0f}")
ph = np.radians(D['body_phi']); A = np.c_[np.ones(len(ph)), np.cos(ph), np.sin(ph)]
cf, *_ = np.linalg.lstsq(A, prm[:, 2], rcond=None); fitv = A @ cf
print(f"   tilt per outline (deg): median |tilt| {np.median(np.abs(prm[:,2])):.2f}; share explained by one axis tilt"
      f" (a once-per-turn pattern): {1 - np.var(prm[:,2]-fitv)/np.var(prm[:,2]):.2f}")

# 2. curvature along the reference outline (smoothed 1 mm)
s = np.r_[0, np.cumsum(np.hypot(*np.diff(ref, axis=0).T))]
sm = lambda x: gaussian_filter1d(x, 1.0 / 0.2)
x, y = sm(ref[:, 0]), sm(ref[:, 1]); dx, dy = np.gradient(x), np.gradient(y); ddx, ddy = np.gradient(dx), np.gradient(dy)
k = (dx * ddy - dy * ddx) / np.power(dx**2 + dy**2, 1.5) / 0.2      # 1/mm, sign: + turns left
# concave = surface bends inward (towards the material is outside). Orientation: path goes base -> rim with material on the left
# (axis side). Test sign with the body bulge (convex): its sign is the convex sign.
mid = np.argmax(ref[:, 0]); convex_sign = np.sign(np.median(k[max(mid-20,0):mid+20]))
conc = -convex_sign * k
print("2. Tightest concave curves (a round tool tip must be smaller than these):")
idx = [i for i in range(5, len(k)-5) if conc[i] > 0.05 and conc[i] == conc[max(0,i-15):i+15].max()]
for i in sorted(idx, key=lambda i: -conc[i])[:6]:
    print(f"   z {ref[i,1]:6.1f} mm, r {ref[i,0]:5.1f} mm: concave radius {1/conc[i]:5.2f} mm")

# 3. tracer error vs tool tip radius (raster 0.05 mm)
h = 0.05; r0, r1 = 0, ref[:, 0].max() + 3; z0, z1 = ref[:, 1].min() - 3, ref[:, 1].max() + 3
nr, nz = int((r1 - r0) / h), int((z1 - z0) / h)
from matplotlib.path import Path
poly = np.r_[[[0, ref[0, 1]]], ref, [[0, ref[-1, 1]]]]
R, Z = np.meshgrid(r0 + h * np.arange(nr), z0 + h * np.arange(nz), indexing='ij')
solid = Path(poly).contains_points(np.c_[R.ravel(), Z.ravel()]).reshape(nr, nz)
print("3. Tool tip radius -> material a tracer cannot remove (worst place, um):")
res3 = {}
for rho in (0.5, 1, 2, 3, 5):
    n = int(rho / h); yy, xx = np.mgrid[-n:n+1, -n:n+1]; disk = xx**2 + yy**2 <= n * n
    pad = np.pad(solid, n + 2); cl = binary_closing(pad, structure=disk)[n+2:-n-2, n+2:-n-2]
    extra = cl & ~solid
    if extra.any():
        dist = distance_transform_edt(~solid) * h; worst = dist[extra].max() * 1e3
        wi = np.unravel_index(np.argmax(np.where(extra, dist, 0)), extra.shape)
        print(f"   rho {rho:3.1f} mm: worst {worst:6.0f} um at z {Z[wi]:.1f} r {R[wi]:.1f}; area left {extra.sum()*h*h:.2f} mm2")
    else: worst = 0; print(f"   rho {rho:3.1f} mm: nothing left")
    res3[rho] = worst

# 4. handle outline vs body (aligned the same way, using only points outside the handle band to align)
H = [np.asarray(q) for q in D['handle']]
hc = max(H, key=lambda q: q[:, 0].max())
d0 = tree.query(hc)[0]; band = d0 > 1.0
zb = hc[band, 1]; lo, hi = np.percentile(zb, [2, 98])
qa, x = align(hc[(hc[:, 1] < lo - 2) | (hc[:, 1] > hi + 2)])
dd = tree.query(qa)[0]; z = qa[:, 1]
print(f"4. Outline through a handle: the handle stands out between z {lo:.1f} and {hi:.1f} mm (up to {d0.max():.1f} mm).")
print("   Outside the handle band it matches the body outline to, rms um: " +
      ", ".join(f"{n_} {np.sqrt(np.mean(dd[(z > a) & (z < b)]**2))*1e3:.0f}" for n_, (a, b) in REG.items() if ((z > a) & (z < b)).any()))
print(f"   Handle angles (outline stands out > 5 mm): {[round(p) for p, e in zip(phi, ex) if e > 5]}")
json.dump(dict(ref=ref.round(3).tolist(), handle=hc.round(3).tolist(), shape_diff_um=shp, tracer=res3,
               handle_deg=[float(p) for p, e in zip(phi, ex) if e > 5]),
          open(f'{_A}/wholeprofile/analyse_{name}.json', 'w'))
