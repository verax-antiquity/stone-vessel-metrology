import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, glob, numpy as np
S = WORK
from scipy.ndimage import gaussian_filter1d
N = 1440; th = np.arange(N)*2*np.pi/N; W = 16   # window +-4 deg
bins = list(range(0, 95, 5))
def curv(x, y):
    A = np.c_[x, y, np.ones_like(x)]; b = -(x**2 + y**2); c = np.linalg.lstsq(A, b, rcond=None)[0]
    xc, yc = -c[0]/2, -c[1]/2; R = np.sqrt(xc**2 + yc**2 - c[2])
    sgn = 1 if (xc*np.mean(x) + yc*np.mean(y)) < (np.mean(x)**2 + np.mean(y)**2) else -1   # centre on the inside -> convex
    return sgn / R
print("outline curvature x mean radius, by angle from the handle (1 = round like the jar, 0 = straight/flat, <0 = concave)")
print("jar               handle in slices? | " + ' '.join(f"{b:>4d}" for b in bins[:-1]))
for f in sorted(glob.glob(S + '/roots/*.json')):
    d = json.load(open(f)); prof = []; hand = []
    for s in d['slices']:
        r = np.array([np.nan if v is None else v for v in s['r']])
        ok = np.isfinite(r)
        if ok.mean() < 0.8: continue
        r = np.interp(th, th[ok], r[ok], period=2*np.pi); r = gaussian_filter1d(r, 2, mode='wrap')
        Rm = np.median(r); x, y = r*np.cos(th), r*np.sin(th)
        for hc in (d['hline'], d['hline'] + 180):
            i0 = int(round(np.radians(hc % 360)/(2*np.pi)*N)) % N
            hand.append(r[i0] - np.median(r[(np.arange(N) - i0) % N > N//8][:]))
            for side in (1, -1):
                row = []
                for b0, b1 in zip(bins[:-1], bins[1:]):
                    ks = []
                    for psi in np.arange(b0, b1, 1.0):
                        i = (i0 + side*int(psi*N/360)) % N; idx = (np.arange(i-W, i+W+1)) % N
                        ks.append(curv(x[idx], y[idx])*Rm)
                    row.append(np.median(ks))
                prof.append(row)
    if not prof: print(d['name'], 'no full slices'); continue
    p = np.median(np.array(prof), 0); hp = np.median(hand)*1e3
    print(f"{d['name']:18s} bump at handle {hp:+6.0f} um | " + ' '.join(f"{v:4.1f}" for v in p))
