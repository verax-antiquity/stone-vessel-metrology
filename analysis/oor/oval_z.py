import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, numpy as np, io, contextlib, sys
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()): import oor_sym as O
from oor_an import resid
Sd = WORK + '/oor/'
print("oval per height band (8 bands, bottom -> top of measured body), body only (+-50 deg round the handle line left out)")
print("each cell: size um / long axis vs handle line deg (90 = across); then size as a fraction of radius x1000")
for n, v in O.out.items():
    if n.startswith(('SYN','MASK')) or n == 'vase-5-WM': continue
    z, a, R = resid(n); line = v['hline']
    d = json.load(open(Sd + n + '.json')); P = np.array([[np.nan if q is None else q for q in r] for r in d['P']])
    if P.shape[0] != len(d['ang']): P = P.T
    r0 = np.interp(z, np.array(d['z']), np.nanmean(P, 0))
    sel = np.ones_like(a, bool) if line is None else abs(np.degrees((a - np.radians(line) + np.pi/2) % np.pi - np.pi/2)) > 50
    aa = a[sel]; M = np.c_[np.ones_like(aa), np.cos(aa), np.sin(aa), np.cos(2*aa), np.sin(2*aa)]
    c = np.linalg.lstsq(M, R[sel], rcond=None)[0]; C = c[3] + 1j*c[4]
    cells, rel = [], []
    for b in np.array_split(np.arange(len(z)), 8):
        Cb = C[b].mean(); s = abs(Cb)*1e3
        ang = '  -' if line is None else f"{abs(((np.degrees(np.angle(Cb))/2 - line + 90) % 180) - 90):3.0f}"
        cells.append(f"{s:4.0f}/{ang}"); rel.append(f"{abs(Cb)/r0[b].mean()*1e3:4.1f}")
    # steadiness of direction: spread of axis angle over bands
    print(f"{n:18s} " + ' '.join(cells) + "  | rel " + ' '.join(rel))
