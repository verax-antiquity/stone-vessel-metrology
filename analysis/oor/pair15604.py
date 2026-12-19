import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import numpy as np, io, contextlib, sys
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()): import oor_sym as O
from pair_ovaldip import per_z
from oor_an import resid
hi, lo = 'UC15604-hi-pub', 'UC15604-lo-pub'
zh, Ch, dh = per_z(hi, O.out[hi]['hline']); zl, Cl, dl = per_z(lo, O.out[lo]['hline'])
zr, ar, Rh = resid(hi)[0], None, None
print('z ranges', zh.min(), zh.max(), zl.min(), zl.max())
best = []
for flip in (False, True):
    for dz in np.arange(-30, 30.1, 0.5):
        zz = (-zl if flip else zl) + dz; o = np.argsort(zz)
        lo_, hi_ = max(zh.min(), zz.min()), min(zh.max(), zz.max())
        if hi_ - lo_ < 15: continue
        g = np.arange(lo_, hi_, 0.25)
        da, db = np.interp(g, zh, dh), np.interp(g, zz[o], dl[o])
        A = np.interp(g, zh, Ch.real) + 1j*np.interp(g, zh, Ch.imag); B = np.interp(g, zz[o], Cl[o].real) + 1j*np.interp(g, zz[o], Cl[o].imag)
        best.append((np.corrcoef(da, db)[0,1] + np.real(np.vdot(A,B))/np.linalg.norm(A)/np.linalg.norm(B), flip, dz, hi_-lo_))
best.sort(reverse=True); print(best[:5])
