import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, numpy as np, io, contextlib, sys
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()): import oor_sym as O
from oor_an import resid
from scipy.signal import lombscargle
def rest(n, line):
    z, a, R = resid(n)
    psi = np.degrees((a - np.radians(line) + np.pi/2) % np.pi - np.pi/2)
    k = abs(psi) > 50; a, R = a[k], R[k]
    # refit circle on the remaining arcs, per slice
    M = np.c_[np.ones_like(a), np.cos(a), np.sin(a)]; R = R - M @ np.linalg.lstsq(M, R, rcond=None)[0]
    # also remove a smooth oval left in the two arcs (k=2), so what is left is the finer pattern
    M2 = np.c_[M, np.cos(2*a), np.sin(2*a)]; R2 = R - M2 @ np.linalg.lstsq(M2, R, rcond=None)[0]
    U, s, Vt = np.linalg.svd(R2, full_matrices=False)
    return z, a, R, R2, s[0]**2/(s**2).sum(), U[:, 0]*s[0]*np.sign(Vt[0].sum())/np.sqrt(len(z)), Vt[0]
rng = np.random.default_rng(0)
print(f"{'jar':18s} rest rms | after oval | vertical share | pattern rms | best period deg (power)")
P = {}
for n, v in O.out.items():
    line = v['hline'] if v['hline'] is not None else (O.out[n.replace('SYN-','').replace('MASK-','')]['hline'] if False else None)
    if line is None:
        if not n.startswith(('SYN','MASK')): continue
        line = rng.uniform(0, 180)
    z, a, R, R2, sh, pat, prof = rest(n, line); P[n] = (a, pat)
    w = 2*np.pi/np.radians(np.arange(6, 80, 0.5)); pg = lombscargle(a, pat - pat.mean(), w, normalize=True)
    print(f"{n:18s} {np.sqrt(np.mean(R**2))*1e3:7.0f} | {np.sqrt(np.mean(R2**2))*1e3:5.0f} | {sh:.2f} | {np.sqrt(np.mean(pat**2))*1e3:5.0f} | {np.degrees(2*np.pi/w[pg.argmax()]):5.1f} ({pg.max():.2f})")
def corr(n1, n2):
    a1, p1 = P[n1]; a2, p2 = P[n2]; y = np.interp(a1, np.sort(a2), p2[np.argsort(a2)], period=2*np.pi)
    x, y = p1 - p1.mean(), y - y.mean(); return x @ y / np.sqrt((x @ x)*(y @ y))
print("\nleftover pattern, same jar two scans (same frame):")
for a_, b_ in [('UC14996-hi-pub','UC14996-lo-pub'),('UC15603-hi-pub','UC15603-lo-pub'),('UC15604-hi-pub','UC15604-lo-pub'),('UC15606-hi-pub','UC15606-lo-pub'),('Vase-5','vase-5-WM')]:
    print(f"  {a_[:7]} {corr(a_, b_):+.2f}")
