import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import numpy as np, io, contextlib, sys
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()): import remainder as Rm
import oor_sym as O
from oor_an import resid
from scipy.ndimage import gaussian_filter1d
DZq = 0.25
def rest_map(n, sm, binw, doval=True):
    v = O.out[n]; z, a, R = resid(n)
    if doval:
        M = np.c_[np.cos(2*a), np.sin(2*a)]; c = gaussian_filter1d(np.linalg.lstsq(M, R, rcond=None)[0], sm/DZq, axis=1); R = R - M @ c
    if v['hline'] is not None and binw:
        psi = abs(np.degrees((a - np.radians(v['hline']) + np.pi/2) % np.pi - np.pi/2)); Dp = np.zeros_like(R)
        for lo in range(0, 90, binw):
            s = (psi >= lo) & (psi < lo + binw)
            if s.any(): Dp[s] = gaussian_filter1d(R[s].mean(0), sm/DZq)[None]
        R = R - (Dp - Dp.mean(0)[None])
    return z, a, R
import json
print("half-correlation length (round mm / up mm) and rms um, for different removal settings")
print(f"{'jar':16s} " + '  '.join(f"{t:>20s}" for t in ['sm2 bin5', 'sm5 bin10 (used)', 'sm10 bin20', 'nothing removed']))
for n in ['UC14996-hi-pub','UC15606-hi-pub','UC15603-hi-pub','UC5408A-lo','UC6192-lo','UC19201','UC6347','Vase-5','SYN-UC19201','SYN-UC6347']:
    d = json.load(open(WORK + '/oor/' + n + '.json')); P = np.array([[np.nan if q is None else q for q in r] for r in d['P']])
    if P.shape[0] != len(d['ang']): P = P.T
    r0 = np.nanmean(P); cells = []
    for sm, bw, dov in ((2, 5, True), (5, 10, True), (10, 20, True), (5, 0, False)):
        z, a, R = rest_map(n, sm, bw, dov); da = np.median(np.diff(np.sort(a))) * r0
        cells.append(f"{Rm.corrlen(R, 0, da):5.1f}/{Rm.corrlen(R, 1, DZq):5.1f} {R.std()*1e3:4.0f}um")
    print(f"{n:16s} " + '  '.join(f"{c:>20s}" for c in cells))
