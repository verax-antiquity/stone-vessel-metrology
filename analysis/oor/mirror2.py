"""Mirror test without the bias of mirror.py. rest_map removes the handle dip as band means of |angle from
handle line|, which deletes the mirror-symmetric part by construction and pushes mirror.py negative.
Here: oval removed only, then a 5 mm high-pass in z (drops the slow dip shape the same way for every axis).
Mirror correlation about the handle line vs about every other axis."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import numpy as np, io, contextlib, sys
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()):
    import oor_sym as O
from oor_an import resid
from scipy.ndimage import gaussian_filter1d
from mirror import grid, mcorr
DZ = 0.25
print(f"{'jar':18s} | handle line | 90 deg to it | other axes mean sd | z (handle line)")
for n, v in O.out.items():
    if v.get('hline') is None or n.startswith(('SYN', 'MASK')) or 'UC15585' in n or n.endswith('F'): continue
    z, a, R = resid(n)
    M = np.c_[np.cos(2*a), np.sin(2*a)]; R = R - M @ np.linalg.lstsq(M, R, rcond=None)[0]
    R = R - gaussian_filter1d(R, 5/DZ, axis=1)
    G = grid(a, R); h = v['hline'] % 180
    bs = np.arange(0, 180, 3.0); c = np.array([mcorr(G, b) for b in bs])
    d = lambda b, t: abs(((b - t + 90) % 180) - 90)
    oth = c[[d(b, h) > 20 and d(b, h + 90) > 20 for b in bs]]; oth = oth[np.isfinite(oth)]
    ch, cp = mcorr(G, h), mcorr(G, h + 90)
    print(f"{n:18s} | {ch:+.2f}       | {cp:+.2f}        | {oth.mean():+.2f} {oth.std():.2f}      | {(ch-oth.mean())/oth.std():+.1f}")
