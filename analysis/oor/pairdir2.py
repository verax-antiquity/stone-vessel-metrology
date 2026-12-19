import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, numpy as np, sys
sys.path.insert(0, WORK)
from pairdir_an import load, bend
for j in ['UC14996', 'UC15603', 'UC15604', 'UC15606']:
    za, Ra, Ca = load(j + '-hi-pub'); zb, Rb, Cb = load(j + '-lo-pub')
    best = None
    for dz in np.arange(-20, 20.01, 0.25):
        lo, hi = max(za.min(), zb.min() + dz), min(za.max(), zb.max() + dz)
        if hi - lo < 15: continue
        g = np.arange(lo, hi, 0.25); e = np.sqrt(np.mean((np.interp(g, za, Ra) - np.interp(g - dz, zb, Rb))**2))
        if best is None or e < best[0]: best = (e, dz)
    e, dz = best; lo, hi = max(za.min(), zb.min() + dz), min(za.max(), zb.max() + dz); g = np.arange(lo, hi, 0.25)
    I = lambda z, c: np.interp(g, z, c.real) + 1j*np.interp(g, z, c.imag)
    ba = bend(g, I(za, Ca[0])); bb = bend(g, I(zb + dz, Cb[0]))
    for rot in (0, 3, 6, 357, 354):
        b2 = bb * np.exp(-1j*np.radians(rot)); c = np.real(np.vdot(ba, b2)) / np.linalg.norm(ba) / np.linalg.norm(b2)
        print(f"{j} dz {dz:+.1f} rot {rot:3d}: direction agreement {c:+.2f}  (sizes {np.sqrt(np.mean(abs(ba)**2))*1e3:.0f}/{np.sqrt(np.mean(abs(bb)**2))*1e3:.0f} um)")
