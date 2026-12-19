import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import numpy as np, io, contextlib, sys
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()): import oor_sym as O
from oor_an import resid
DZ = {'UC14996': -1.0, 'UC15603': 7.2, 'UC15604': 9.8, 'UC15606': 6.8}   # z_hi = z_lo + dz (radius-profile match)
def per_z(n, line):
    z, a, R = resid(n)
    psi = np.degrees((a - np.radians(line) + np.pi/2) % np.pi - np.pi/2)
    sel = abs(psi) > 50; aa = a[sel]
    M = np.c_[np.ones_like(aa), np.cos(aa), np.sin(aa), np.cos(2*aa), np.sin(2*aa)]
    c = np.linalg.lstsq(M, R[sel], rcond=None)[0]; C = c[3] + 1j*c[4]
    dip = R[(abs(psi) >= 25) & (abs(psi) < 45)].mean(0) - R[abs(psi) >= 60].mean(0)
    return z, C, dip
print("both scans of each jar, common heights, 5 bands. cells: oval size um / direction vs handles deg | dip um (flanks 25-45 deg)")
for j, dz in DZ.items():
    hi, lo = j + '-hi-pub', j + '-lo-pub'
    zh, Ch, dh = per_z(hi, O.out[hi]['hline']); zl, Cl, dl = per_z(lo, O.out[lo]['hline']); zl = zl + dz
    g = np.arange(max(zh.min(), zl.min()), min(zh.max(), zl.max()), 0.25)
    I = lambda z, v: np.interp(g, z, v.real) + 1j*np.interp(g, z, v.imag)
    A, B = I(zh, Ch), I(zl, Cl); da, db = np.interp(g, zh, dh), np.interp(g, zl, dl)
    line = O.out[hi]['hline']
    for tag, C, d in (('hi', A, da), ('lo', B, db)):
        cells = []
        for b in np.array_split(np.arange(len(g)), 5):
            Cb = C[b].mean(); cells.append(f"{abs(Cb)*1e3:4.0f}/{abs(((np.degrees(np.angle(Cb))/2 - line + 90) % 180) - 90):3.0f} | {d[b].mean()*1e3:+5.0f}")
        print(f"{j} {tag} z {g.min():4.0f}-{g.max():4.0f}:  " + '   '.join(cells))
    # agreement: oval as a complex number per height (size and direction together), and dip profile
    co = np.real(np.vdot(A, B))/np.linalg.norm(A)/np.linalg.norm(B); cd = np.corrcoef(da, db)[0, 1]
    print(f"   agreement: oval (size+direction, up the jar) {co:+.2f};  dip profile up the jar {cd:+.2f};  mean dip {da.mean()*1e3:+.0f} / {db.mean()*1e3:+.0f} um\n")
