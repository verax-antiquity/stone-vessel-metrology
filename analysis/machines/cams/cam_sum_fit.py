"""Summing cams: can PV001's outline r(z) be made by adding/subtracting a few timed cam inputs?
Each input = one round (eccentric) cam turned through half a turn while the carriage passes its window:
its follower rises (or, through a reversing lever, falls) by a, as a raised-cosine step from z_i to z_i + w_i,
and holds outside the window. Tool radius = r0 + sum of inputs (a summing lever / whiffletree, as in Kelvin's
tide predictor). Also a 'lever-arc' input: a lever pushed by a pin gives a circular-arc ramp; tried as a variant.
Error: normal distance from the scan outline to the model curve. Writes cam_sum_fit_Vase.txt/.json (or _nolip with ZTOP=-9)."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, sys, numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
O = np.array(json.load(open(_A + '/wholeprofile/analyse_Vase.json'))['ref'])
ZTOP = float(__import__('os').environ.get('ZTOP', '1'))   # fit only below this height (lip excluded if ZTOP=-9)
O = O[O[:, 1] < ZTOP]
r_d, z_d = O[:, 0], O[:, 1]
zz = np.linspace(z_d.min(), z_d.max(), 6000)

def step(z, z0, w, kind):
    t = np.clip((z - z0) / w, 0, 1)
    if kind == 'cos': return 0.5 - 0.5 * np.cos(np.pi * t)          # round cam, half turn
    return 1 - np.sqrt(np.clip(1 - t * t, 0, 1)) if kind == 'arc' else t   # quarter-circle ramp (lever arc) / linear

def model(p, z, kind):
    n = (len(p) - 1) // 3; r = np.full_like(z, p[0])
    for i in range(n): r += p[1 + 3 * i] * step(z, p[2 + 3 * i], np.exp(p[3 + 3 * i]), kind)
    return r

def resid(p, kind):
    return model(p, z_d, kind) - r_d

def fit(n, kind, seeds=3, rng=np.random.default_rng(1)):
    best = None
    for sd in range(seeds):
        # windows: evenly spaced in arc length weighted by sqrt(curvature) (more inputs where the outline bends), jittered
        s_d = np.r_[0, np.cumsum(np.hypot(np.diff(r_d), np.diff(z_d)))]
        t = np.gradient(O, s_d, axis=0); k = np.gradient(np.unwrap(np.arctan2(t[:, 1], t[:, 0])), s_d)
        from scipy.ndimage import gaussian_filter1d
        w8 = np.sqrt(np.abs(gaussian_filter1d(k, 2))) + 0.05; c = np.r_[0, np.cumsum(0.5 * (w8[1:] + w8[:-1]) * np.diff(s_d))]
        cs = np.sort(np.linspace(0, c[-1], n + 1) + (rng.normal(0, 0.3 * c[-1] / n, n + 1) if sd else 0)); cs[0], cs[-1] = 0, c[-1]
        edges = np.interp(np.interp(cs, c, s_d), s_d, z_d)
        p = [r_d[0]]
        for a, b in zip(edges[:-1], edges[1:]):
            p += [np.interp(b, z_d, r_d) - np.interp(a, z_d, r_d), a, np.log(max(b - a, 0.3))]
        q = least_squares(resid, np.array(p), args=(kind,), max_nfev=1500).x
        P = np.c_[model(q, zz, kind), zz]; d, _ = cKDTree(P).query(O)
        rms = np.sqrt(np.mean(d ** 2)) * 1000
        if best is None or rms < best[0]: best = (rms, d.max() * 1000, q)
    return best

if __name__ == '__main__':
    out = {}; lines = ['Summed timed cam inputs fitted to PV001 outline r(z) (foot -> rim). rms / max normal distance, um.']
    for kind in ('cos', 'arc'):
        for n in [int(x) for x in (sys.argv[1:] or ['6', '10', '14', '18'])]:
            rms, mx, q = fit(n, kind); out[f'{kind}_{n}'] = dict(rms=rms, max=mx, p=q.tolist())
            ups = sum(1 for i in range((len(q) - 1) // 3) if q[1 + 3 * i] > 0)
            lines.append(f'{"round cam (half-turn)" if kind=="cos" else "lever arc            "} inputs {n:2d}: rms {rms:6.1f}  max {mx:6.0f}   (adding {ups}, subtracting {n-ups})')
            print(lines[-1], flush=True)
    open(_A + '/machines/cams/cam_sum_fit_Vase' + ('' if ZTOP > 0 else '_nolip') + '.txt', 'w').write('\n'.join(lines) + '\n')
    json.dump(out, open(_A + '/machines/cams/cam_sum_fit_Vase' + ('' if ZTOP > 0 else '_nolip') + '.json', 'w'))
