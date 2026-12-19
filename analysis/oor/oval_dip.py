import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import numpy as np, io, contextlib, sys
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()): import oor_sym as O
from oor_an import resid
print("oval from the whole outline vs oval from the body only (+-50 deg around the handle line left out)")
print(f"{'jar':18s} whole: size um, axis vs handles | body only: size um, axis vs handles | dip at handle line (um)")
rows = []
for n, v in O.out.items():
    if v['hline'] is None or n.startswith(('SYN','MASK')) or n.endswith('lo-pub') or n == 'vase-5-WM': continue
    z, a, R = resid(n)
    def oval(sel):
        aa = a[sel]; M = np.c_[np.ones_like(aa), np.cos(aa), np.sin(aa), np.cos(2*aa), np.sin(2*aa)]
        c = np.linalg.lstsq(M, R[sel], rcond=None)[0]; C = (c[3] + 1j*c[4]).mean()
        return abs(C)*1e3, abs(((np.degrees(np.angle(C))/2 - v['hline'] + 90) % 180) - 90)
    psi = np.degrees((a - np.radians(v['hline']) + np.pi/2) % np.pi - np.pi/2)
    w = oval(np.ones_like(a, bool)); b = oval(abs(psi) > 50)
    dip = (R[abs(psi) < 30].mean() - R[abs(psi) > 60].mean())*1e3
    rows.append((n, w, b, dip))
    print(f"{n:18s} {w[0]:6.0f}  {w[1]:4.0f} deg   | {b[0]:6.0f}  {b[1]:4.0f} deg   | {dip:+6.0f}")
