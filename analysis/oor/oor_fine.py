import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, numpy as np, sys
sys.path.insert(0, WORK)
from oor_an import resid
from scipy.signal import lombscargle
from scipy.ndimage import gaussian_filter1d
D = json.load(open(WORK + '/oor_an.json'))
print(f"{'jar':22s} fine rms um (periods 6-45 deg) | best period | power | vertical share of fine part")
for n in D:
    z, a, R = resid(n)
    # remove smooth part (periods > 45 deg) by fitting harmonics up to k=8 per slice
    M = np.c_[[np.ones_like(a)] + sum([[np.cos(k*a), np.sin(k*a)] for k in range(1, 9)], [])].T
    F = R - M @ np.linalg.lstsq(M, R, rcond=None)[0]
    F = gaussian_filter1d(F, 4, axis=1)          # 1 mm smoothing along height to drop noise
    U, s, Vt = np.linalg.svd(F, full_matrices=False); share = s[0]**2/(s**2).sum()
    pat = U[:, 0]*s[0]/np.sqrt(len(z))
    w = 2*np.pi/np.radians(np.arange(6, 46, 0.5)); pg = lombscargle(a, pat-pat.mean(), w, normalize=True)
    print(f"{n:22s} {np.sqrt(np.mean(F**2))*1e3:6.1f} | {np.degrees(2*np.pi/w[pg.argmax()]):5.1f} | {pg.max():.2f} | {share:.2f}")
