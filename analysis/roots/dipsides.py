import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, glob, numpy as np
S = WORK
N = 720; th = np.arange(N)*2*np.pi/N
def circ(x, y):
    A = np.c_[x, y, np.ones_like(x)]; c = np.linalg.lstsq(A, x**2 + y**2, rcond=None)[0]
    xc, yc = c[0]/2, c[1]/2; R = np.sqrt(c[2] + xc**2 + yc**2); return np.hypot(x-xc, y-yc) - R
print("A) dip per handle, and per flank (left/right of each handle), mean over body slices below the handle zone, um")
print("B) out-of-round rms per slice (um): all angles | excluding +-50 deg around each handle line | only the two excluded bands")
for f in sorted(glob.glob(S + '/rootsz/*.json')):
    d = json.load(open(f)); rows = []; pr = []
    for s in d['slices']:
        z = s['z']
        if not (d['z0'] <= z <= d['z1']): continue
        r = np.array([np.nan if v is None else v for v in s['r']])
        if np.isfinite(r).mean() < 0.9: continue
        one = []
        for hc in (d['hline'], d['hline'] + 180):
            psi = np.degrees((th - np.radians(hc) + np.pi) % (2*np.pi) - np.pi)
            ref = np.nanmedian(r[(abs(psi) >= 60) & (abs(psi) <= 90)])
            L = np.nanmean(r[(psi >= 20) & (psi <= 45)]) - ref; Rr = np.nanmean(r[(psi <= -20) & (psi >= -45)]) - ref
            on = np.nanmean(r[abs(psi) < 8]) - ref
            one += [on, L, Rr]
        if max(abs(one[0]), abs(one[3])) > 0.8: continue      # handle itself in this slice
        rows.append(one)
        ok = np.isfinite(r); x, y = r[ok]*np.cos(th[ok]), r[ok]*np.sin(th[ok]); e = circ(x, y)
        psi = np.degrees((th[ok] - np.radians(d['hline']) + np.pi/2) % np.pi - np.pi/2)
        keep = abs(psi) > 50; e2 = circ(x[keep], y[keep])
        pr.append((np.sqrt(np.mean(e**2)), np.sqrt(np.mean(e2**2)), np.sqrt(np.mean(e[~keep]**2))))
    if not rows: print(d['name'], 'no clean slices'); continue
    a = np.nanmean(np.array(rows), 0)*1e3; p = np.median(np.array(pr), 0)*1e3
    print(f"{d['name']:18s} handle1 line {a[0]:+5.0f} (flanks {a[1]:+5.0f}/{a[2]:+5.0f})  handle2 line {a[3]:+5.0f} (flanks {a[4]:+5.0f}/{a[5]:+5.0f}) | B {p[0]:4.0f} | {p[1]:4.0f} | {p[2]:4.0f}  (n {len(rows)})")
