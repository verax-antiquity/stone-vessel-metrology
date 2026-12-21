"""Tolerances of the rack-timed round cams (8-input fit, below the lip).
(1) each disc stops a random angle error off 0/180 deg; (2) each rack segment starts early/late by a random
amount (window shift); (3) each disc offset made slightly wrong. Monte Carlo, rms change vs the scan outline."""
import os, json, numpy as np
os.environ['ZTOP'] = '-9'
import sys; sys.path.insert(0, os.path.dirname(__file__)); sys.argv = ['x']
import cam_sum_fit as c
from scipy.spatial import cKDTree
p0 = np.array(json.load(open(os.path.join(os.path.dirname(__file__), 'cam_sum_fit_Vase_nolip.json')))['cos_8']['p'])
n = (len(p0) - 1) // 3
def rms_of(model_r):
    d, _ = cKDTree(np.c_[model_r, c.zz]).query(c.O); return np.sqrt(np.mean(d ** 2)) * 1000
def model(p, z, dang=None):
    r = np.full_like(z, p[0])
    for i in range(n):
        a, z0, w = p[1 + 3 * i], p[2 + 3 * i], np.exp(p[3 + 3 * i])
        t = np.clip((z - z0) / w, 0, 1); ph = np.pi * t
        if dang is not None: ph = ph + dang[i, 0] * (t <= 0) + dang[i, 1] * (t >= 1)   # rest-position errors
        r += a * (0.5 - 0.5 * np.cos(ph))
    return r
base = rms_of(model(p0, c.zz)); rng = np.random.default_rng(0)
lines = [f'baseline (8 inputs, below lip): rms {base:.1f} um']
for deg in (0.5, 1, 2, 5, 10):
    v = [rms_of(model(p0, c.zz, np.radians(rng.normal(0, deg, (n, 2))))) for _ in range(40)]
    lines.append(f'detent angle error sd {deg:4.1f} deg: rms {np.mean(v):.1f} um (worst of 40 {max(v):.1f})')
for sh in (0.02, 0.05, 0.1, 0.2, 0.5, 1.0):
    v = []
    for _ in range(40):
        p = p0.copy(); p[2::3] += rng.normal(0, sh, n); v.append(rms_of(model(p, c.zz)))
    lines.append(f'rack start error sd {sh:.2f} mm: rms {np.mean(v):.1f} um (worst {max(v):.1f})')
for e in (0.005, 0.01, 0.02):
    v = []
    for _ in range(40):
        p = p0.copy(); p[1::3] += rng.normal(0, e, n); v.append(rms_of(model(p, c.zz)))
    lines.append(f'disc offset error sd {e*1000:.0f} um: rms {np.mean(v):.1f} um (worst {max(v):.1f})')
print('\n'.join(lines)); open(os.path.join(os.path.dirname(__file__), 'timing_tolerance.txt'), 'w').write('\n'.join(lines) + '\n')
