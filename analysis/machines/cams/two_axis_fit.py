"""Whole profile, lip included: drive both axes from cams. A master shaft position t (= arc length along the
outline, foot -> rim) times every input. r(t) = r0 + sum of raised-cosine steps, z(t) = z0 + sum of steps (two
summing stacks). Fits each axis separately; error = normal distance of the model curve to the scan outline.
Usage: python3 two_axis_fit.py [N per axis ...]"""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, sys, numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
O = np.array(json.load(open(_A + '/wholeprofile/analyse_Vase.json'))['ref'])
s = np.r_[0, np.cumsum(np.hypot(*np.diff(O, axis=0).T))]
tt = np.linspace(0, s[-1], 8000)
def model(p, t):
    n = (len(p) - 1) // 3; y = np.full_like(t, p[0])
    for i in range(n):
        u = np.clip((t - p[2 + 3 * i]) / np.exp(p[3 + 3 * i]), 0, 1); y += p[1 + 3 * i] * (0.5 - 0.5 * np.cos(np.pi * u))
    return y
def fit_axis(y, n, seeds=4, rng=np.random.default_rng(2)):
    best = None
    k = np.abs(gaussian_filter1d(np.gradient(np.gradient(y, s), s), 2)); w8 = np.sqrt(k) + 0.02
    c = np.r_[0, np.cumsum(0.5 * (w8[1:] + w8[:-1]) * np.diff(s))]
    for sd in range(seeds):
        cs = np.sort(np.linspace(0, c[-1], n + 1) + (rng.normal(0, 0.3 * c[-1] / n, n + 1) if sd else 0)); cs[0], cs[-1] = 0, c[-1]
        e = np.interp(cs, c, s); p = [y[0]]
        for a, b in zip(e[:-1], e[1:]): p += [np.interp(b, s, y) - np.interp(a, s, y), a, np.log(max(b - a, 0.2))]
        q = least_squares(lambda p: model(p, s) - y, np.array(p), max_nfev=2000).x
        err = np.sqrt(np.mean((model(q, s) - y) ** 2))
        if best is None or err < best[0]: best = (err, q)
    return best[1]
lines = ['Two-axis cam summing, whole PV001 outline incl. lip (master = arc length).']
res = {}
for n in [int(a) for a in (sys.argv[1:] or ['8', '12', '16', '20'])]:
    qr = fit_axis(O[:, 0], n); qz = fit_axis(O[:, 1], n)
    P = np.c_[model(qr, tt), model(qz, tt)]; d, _ = cKDTree(P).query(O)
    parts = {nm: np.sqrt(np.mean(d[m] ** 2)) * 1000 for nm, m in [('foot+body', O[:, 1] < -20), ('neck', (O[:, 1] >= -20) & (O[:, 1] < -9)), ('lip', O[:, 1] >= -9)]}
    lines.append(f'{n:2d} inputs per axis ({2*n} total): rms {np.sqrt(np.mean(d**2))*1000:6.1f} um, max {d.max()*1000:5.0f} | ' + ', '.join(f'{k} {v:.0f}' for k, v in parts.items()))
    print(lines[-1], flush=True); res[n] = dict(r=qr.tolist(), z=qz.tolist())
open(_A + '/machines/cams/two_axis_fit.txt', 'w').write('\n'.join(lines) + '\n')
json.dump(res, open(_A + '/machines/cams/two_axis_fit.json', 'w'))
