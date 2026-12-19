import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, glob, numpy as np
S = WORK
N = 720; th = np.arange(N)*2*np.pi/N
print("radius on the handle line minus radius 60-90 deg away (um), by height; handle = big +, dip = -")
for f in sorted(glob.glob(S + '/rootsz/*.json')):
    d = json.load(open(f)); H = d['H']; rows = []
    for s in d['slices']:
        r = np.array([np.nan if v is None else v for v in s['r']])
        if np.isfinite(r).mean() < 0.5: continue
        vals = []
        for hc in (d['hline'], d['hline'] + 180):
            psi = np.degrees((th - np.radians(hc) + np.pi) % (2*np.pi) - np.pi)
            on = np.nanmax(r[abs(psi) < 8]) if np.isfinite(r[abs(psi) < 8]).any() else np.nan
            ref = np.nanmedian(r[(abs(psi) >= 60) & (abs(psi) <= 90)])
            vals.append(on - ref)
        rows.append((s['z'], np.nanmean(vals)*1e3))
    z, v = np.array(rows).T
    hz = z[v > 1000]                       # handle protrudes > 1 mm
    hs = f"handle {hz.min():.0f}-{hz.max():.0f} mm" if len(hz) else "no handle > 1 mm"
    dz = z[v < -150]
    ds = f"dip < -150 um at {dz.min():.0f}-{dz.max():.0f} mm (deepest {v.min():.0f} um at {z[np.argmin(v)]:.0f} mm)" if len(dz) else f"no dip below -150 um (min {v.min():.0f})"
    print(f"{d['name']:18s} height {H:5.1f} | {hs:22s} | {ds} | body measured {d['z0']:.0f}-{d['z1']:.0f}")
    print("      profile every 5 mm: " + ' '.join(f"{z[i]:.0f}:{v[i]:+.0f}" for i in range(0, len(z), 5)))
