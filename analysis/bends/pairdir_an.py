import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, numpy as np
from scipy.ndimage import gaussian_filter1d
S = WORK + '/bj/'
def load(n):
    d = json.load(open(S + f'P-{n}.json')); z = np.array(d['z']); P = np.array(d['P']); a = np.array(d['ang'])
    K = 6; M = [np.ones_like(a)] + sum([[np.cos(k*a), np.sin(k*a)] for k in range(1, K+1)], [])
    M = np.array(M).T; C = np.linalg.lstsq(M, P, rcond=None)[0]   # (1+2K) x nz
    Ck = C[1::2] + 1j*C[2::2]                                       # K x nz complex
    return z, C[0], Ck
def bend(z, c1):
    A = np.c_[np.ones_like(z), z]; r = c1 - A @ np.linalg.lstsq(A, c1, rcond=None)[0]
    return gaussian_filter1d(r.real, 12) + 1j*gaussian_filter1d(r.imag, 12)
for j in ['UC14996', 'UC15603', 'UC15604', 'UC15606']:
    za, Ra, Ca = load(j + '-hi-pub'); zb, Rb, Cb = load(j + '-lo-pub')
    # height shift: match mean radius profiles
    best = None
    for dz in np.arange(-20, 20.01, 0.25):
        lo, hi = max(za.min(), zb.min() + dz), min(za.max(), zb.max() + dz)
        if hi - lo < 15: continue
        g = np.arange(lo, hi, 0.25); e = np.sqrt(np.mean((np.interp(g, za, Ra) - np.interp(g - dz, zb, Rb))**2))
        if best is None or e < best[0]: best = (e, dz)
    e, dz = best; lo, hi = max(za.min(), zb.min() + dz), min(za.max(), zb.max() + dz); g = np.arange(lo, hi, 0.25)
    I = lambda z, c: np.interp(g, z, c.real) + 1j*np.interp(g, z, c.imag)
    A = np.array([I(za, Ca[k]) for k in range(6)]); B = np.array([I(zb - 0 + dz, Cb[k]) for k in range(6)])
    # rotation (and mirror) from harmonics k=2..6
    th = np.radians(np.arange(0, 360, 0.5)); res = []
    for mir in (False, True):
        Bm = np.conj(B) if mir else B
        sc = [sum(np.real(np.vdot(A[k-1], Bm[k-1] * np.exp(-1j*k*t))) for k in range(2, 7)) for t in th]
        i = int(np.argmax(sc)); res.append((sc[i] / np.sqrt(sum(np.vdot(A[k-1],A[k-1]).real for k in range(2,7)) * sum(np.vdot(Bm[k-1],Bm[k-1]).real for k in range(2,7))), th[i], mir))
    fit, t, mir = max(res)
    ba = bend(g, A[0]); bb = bend(g, np.conj(B[0]) if mir else B[0]) * np.exp(-1j*t)
    cos = np.real(np.vdot(ba, bb)) / np.linalg.norm(ba) / np.linalg.norm(bb)
    # direction of the bow's biggest point
    print(f"{j}: height shift {dz:+.1f} mm (radius rms {e*1e3:.0f} um), shared {hi-lo:.0f} mm; rotation {np.degrees(t):.0f} deg mirror {mir}, "
          f"out-of-round match {fit:.2f}; bend size {np.sqrt(np.mean(abs(ba)**2))*1e3:.0f}/{np.sqrt(np.mean(abs(bb)**2))*1e3:.0f} um; "
          f"bend DIRECTION agreement {cos:+.2f}  (+1 same, 0 unrelated, -1 opposite)")
