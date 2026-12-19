"""Are Vase-1's ribs square to the JAR axis or to the SCANNER?
A turned rib is a circle in a plane square to the jar axis: its height is the same at every angle. A scan seam
(the edge of one scanner view or pass) lies in the scanner's own frame. Since the jar sat tilted in the scanner
frame, a seam would sit at a height that varies once per turn (z = a cos + b sin), at the raw tilt.
Per 10-deg sector: radius profile up the jar, minus a smooth curve, then each rib's peak height (sub-sample).
Fit z_peak(angle) = z0 + a cos + b sin and compare that tilt with the raw-frame axis tilt."""
import sys, numpy as np, io, contextlib, trimesh
from scipy.ndimage import uniform_filter1d
from stonevessel.extra import frame
raw = trimesh.load(sys.argv[1])
with contextlib.redirect_stdout(io.StringIO()):
    m, hd, zs = frame(sys.argv[1])
# raw-frame axis tilt: frame() aligns; recover the jar axis in raw coords by matching principal directions
v0 = raw.vertices - raw.vertices.mean(0); v1 = m.vertices - m.vertices.mean(0)
n = min(len(v0), len(v1))
if len(v0) == len(v1):
    U, s, Vt = np.linalg.svd(v1[:n].T @ v0[:n]); Rm = U @ Vt; ax_raw = Rm.T @ [0, 0, 1]
    print(f"jar axis in raw scan frame: tilt {np.degrees(np.arccos(abs(ax_raw[2]))):.2f} deg from raw z")
z0, z1 = m.bounds[:, 2]; Z = np.arange(z0 + 1, z1 - 1, 0.1); NA = 36
G = np.full((NA, len(Z)), np.nan)
for j, z in enumerate(Z):
    s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if s is None: continue
    p = s.vertices[:, :2]; r = np.hypot(*p.T); b = (np.degrees(np.arctan2(p[:, 1], p[:, 0])) % 360 // 10).astype(int)
    for k in range(NA):
        q = b == k
        if q.any(): G[k, j] = r[q].max()
hd = [h % 360 for h in (hd or [])]
ang = np.arange(NA) * 10 + 5; far = np.ones(NA, bool)
for h in hd: far &= np.abs((ang - h + 180) % 360 - 180) > 25
step = int(15 / 0.1)
R = np.nanmedian(G[far], 0); ok = np.isfinite(R)
Rs = uniform_filter1d(uniform_filter1d(np.interp(Z, Z[ok], R[ok]), step, mode='nearest'), step, mode='nearest')
d = R - Rs
from scipy.signal import find_peaks
pk, _ = find_peaks(np.nan_to_num(d), height=0.3, distance=60)
print("ribs (mean profile) at z:", np.round(Z[pk] - z0, 1))
for i in pk:
    zp = []; aa = []
    for k in np.where(far)[0]:
        y = G[k]; g = np.isfinite(y)
        if g.sum() < len(y) * 0.8: continue
        ys = uniform_filter1d(uniform_filter1d(np.interp(Z, Z[g], y[g]), step, mode='nearest'), step, mode='nearest')
        dd = np.interp(Z, Z[g], y[g]) - ys; w = slice(max(i - 30, 1), min(i + 30, len(Z) - 1))
        j = w.start + int(np.argmax(dd[w]))
        if 0 < j < len(Z) - 1:
            a_, b_, c_ = dd[j - 1], dd[j], dd[j + 1]; off = 0.5 * (a_ - c_) / (a_ - 2 * b_ + c_ + 1e-12)
            zp.append(Z[j] + off * 0.1); aa.append(np.radians(ang[k]))
    zp, aa = np.array(zp), np.array(aa)
    A = np.c_[np.ones_like(aa), np.cos(aa), np.sin(aa)]; c, *_ = np.linalg.lstsq(A, zp, rcond=None)
    Rr = R[i]; tilt = np.degrees(np.arctan(np.hypot(c[1], c[2]) / Rr))
    res = zp - A @ c
    print(f"rib at z {Z[i]-z0:6.1f} mm: peak height varies {np.ptp(zp)*1e3:4.0f} um round the jar; once-per-turn part "
          f"{np.hypot(c[1],c[2])*1e3:4.0f} um -> plane tilt {tilt:.3f} deg (direction {np.degrees(np.arctan2(c[2],c[1]))%360:3.0f}); "
          f"leftover rms {res.std()*1e3:3.0f} um, sectors {len(zp)}")
