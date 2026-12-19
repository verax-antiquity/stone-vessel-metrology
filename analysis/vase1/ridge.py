"""Vase-1 outline feature. Mean radius R(z) from the aligned frame, minus a smooth fit (spline over 15 mm),
to find ridges/steps. For each feature: height, width, height above the smooth curve, and whether it runs
all the way round (same at every angle = turned/ruled feature) or only part way."""
import sys, numpy as np, io, contextlib
from scipy.interpolate import UnivariateSpline
from scipy.ndimage import uniform_filter1d
from stonevessel.extra import frame
with contextlib.redirect_stdout(io.StringIO()):
    m, hd, zs = frame(sys.argv[1])
z0, z1 = m.bounds[:, 2]; Z = np.arange(z0 + 1, z1 - 1, 0.25); NA = 72
G = np.full((NA, len(Z)), np.nan)
for j, z in enumerate(Z):
    s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
    if s is None: continue
    p = s.vertices[:, :2]; r = np.hypot(*p.T); th = (np.degrees(np.arctan2(p[:, 1], p[:, 0])) % 360 // 5).astype(int)
    for b in range(NA):
        k = th == b
        if k.any(): G[b, j] = r[k].max()
hd = [h % 360 for h in (hd or [])]
far = np.ones(NA, bool)
for h in hd: far &= np.abs((np.arange(NA) * 5 + 2.5 - h + 180) % 360 - 180) > 25
R = np.nanmedian(G[far], 0); ok = np.isfinite(R)
step = int(15 / 0.25); Rs = uniform_filter1d(np.interp(Z, Z[ok], R[ok]), step, mode='nearest')
Rs = uniform_filter1d(Rs, step, mode='nearest'); d = (R - Rs) * 1e3
print(f"Vase-1: height {z1-z0:.1f} mm, handles {[round(h) for h in hd]} deg")
print(" z mm (from base)  R mm   R - smooth um")
for j in range(0, len(Z), 8): print(f"   {Z[j]-z0:6.1f}   {R[j]:7.2f}  {d[j]:+7.0f}")
# features: local extrema beyond +-150 um
from scipy.signal import find_peaks
for sign, nm in ((1, 'ridge'), (-1, 'groove')):
    pk, pr = find_peaks(sign * np.nan_to_num(d), height=150, distance=8)
    for i in pk:
        half = np.where(sign * d > sign * d[i] / 2)[0]; half = half[np.abs(half - i) < 80]
        seg = np.split(half, np.where(np.diff(half) > 1)[0] + 1); w = [s for s in seg if i in s][0]
        ring = (G[far, i] - Rs[i]) * 1e3
        print(f"{nm} at z {Z[i]-z0:5.1f} mm: {d[i]:+5.0f} um, width (half-height) {len(w)*0.25:.1f} mm; round the jar: "
              f"present {np.mean(sign*ring > sign*d[i]/2)*100:.0f}% of angles, spread {np.nanstd(ring):.0f} um")
