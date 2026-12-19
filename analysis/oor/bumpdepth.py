import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import numpy as np, io, contextlib, sys
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()): import remainder as Rm
from scipy.ndimage import gaussian_filter1d
from scipy.signal import argrelextrema
print("round-the-jar remainder (per-height part removed), lightly smoothed (1 mm up, 1 sample round) to drop scan noise")
print(f"{'jar':16s} rms um | typical hill-to-hollow um (median of local max-min pairs) | 90% of surface within +-um")
for n in ['UC14996-hi-pub','UC14996-lo-pub','UC15606-hi-pub','UC15606-lo-pub','UC5408A-hi-pub','UC6347','UC6192-lo','UC4978-lo','UC15655-lo','UC6226-lo','Vase-5','Vase','SYN-UC6347','MASK-UC6347']:
    z, a, R = Rm.rest_map(n); R = R - R.mean(0)[None]; R = gaussian_filter1d(gaussian_filter1d(R, 4, axis=1), 1, axis=0)
    pv = []
    for j in range(0, R.shape[1], 8):
        r = R[:, j]; mx = argrelextrema(r, np.greater, order=2)[0]; mn = argrelextrema(r, np.less, order=2)[0]
        e = np.sort(np.r_[mx, mn]); pv += list(np.abs(np.diff(r[e])))
    print(f"{n:16s} {R.std()*1e3:5.0f} | {np.median(pv)*1e3:5.0f} | {np.percentile(abs(R), 90)*1e3:5.0f}")
