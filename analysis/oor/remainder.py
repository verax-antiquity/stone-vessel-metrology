import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, numpy as np, io, contextlib, sys
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()): import oor_sym as O
from oor_an import resid
from scipy.ndimage import gaussian_filter1d, label
from scipy.stats import skew, kurtosis
DZ = 0.25
def rest_map(n):
    v = O.out[n]; z, a, R = resid(n)
    M = np.c_[np.cos(2*a), np.sin(2*a)]; c = gaussian_filter1d(np.linalg.lstsq(M, R, rcond=None)[0], 5/DZ, axis=1); R1 = R - M @ c
    if v['hline'] is not None:
        psi = abs(np.degrees((a - np.radians(v['hline']) + np.pi/2) % np.pi - np.pi/2)); Dp = np.zeros_like(R)
        for lo in range(0, 90, 10):
            s = (psi >= lo) & (psi < lo + 10)
            if s.any(): Dp[s] = gaussian_filter1d(R1[s].mean(0), 5/DZ)[None]
        R1 = R1 - (Dp - Dp.mean(0)[None])
    return z, a, R1
def corrlen(x, axis, step):
    x = x - x.mean(axis=axis, keepdims=True); n = x.shape[axis]; c0 = np.mean(x*x)
    for k in range(1, n//2):
        c = np.mean(np.take(x, range(k, n), axis) * np.take(x, range(0, n-k), axis)) / c0
        if c < 0.5: return k*step
    return np.nan
print("remainder after oval and handle dip. skew <0 = pits/dips dominate, >0 = high spots; kurtosis >0 = isolated spots on a quiet surface")
print(f"{'jar':18s} rms | skew  kurt | half-corr length: round mm  up mm | elong | spots>3sd: n, % area, high/low | radius mm")
out = {}
for n in O.out:
    if n == 'vase-5-WM' or 'UC15585' in n: continue
    z, a, R = rest_map(n)
    r0 = 0.0
    d = json.load(open(WORK + '/oor/' + n + '.json')); P = np.array([[np.nan if q is None else q for q in r] for r in d['P']])
    if P.shape[0] != len(d['ang']): P = P.T
    r0 = np.nanmean(P)
    da = np.median(np.diff(np.sort(a))) * r0
    x = R.ravel(); s = x.std()
    la = corrlen(R, 0, da); lz = corrlen(R, 1, DZ)
    lab, nl = label(abs(R) > 3*s); hi = (R > 3*s).sum(); lo = (R < -3*s).sum()
    out[n] = R
    print(f"{n:18s} {s*1e3:4.0f} | {skew(x):+5.2f} {kurtosis(x):5.1f} | {la:5.1f} {lz:5.1f} | {lz/la if la else np.nan:5.1f} | {nl:3d} {100*(abs(R) > 3*s).mean():4.1f}% {hi}/{lo} | {r0:4.0f}")
np.save(WORK + '/remainder_names.npy', np.array(list(out)))
