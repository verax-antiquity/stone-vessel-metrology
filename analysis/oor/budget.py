import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, numpy as np, io, contextlib, sys
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()): import oor_sym as O
from oor_an import resid
from scipy.ndimage import gaussian_filter1d
Sd = WORK + '/oor/'
DZ = 0.25
rows = []; PROF = {}
print("error budget, rms um. intended = a perfectly round, smooth solid of revolution (handles left out)")
print(f"{'jar':18s} | oval | handle-dip | other out-of-round | profile bumps (<10mm) | profile waves (10-20mm) | total")
for n, v in O.out.items():
    if n == 'vase-5-WM' or n.endswith('lo-pub') or 'UC15585' in n: continue
    z, a, R = resid(n)
    d = json.load(open(Sd + n + '.json')); P = np.array([[np.nan if q is None else q for q in r] for r in d['P']])
    if P.shape[0] != len(d['ang']): P = P.T
    r0 = np.interp(z, np.array(d['z']), np.nanmean(P, 0))
    # oval: k=2 per slice, smoothed over 5 mm
    M = np.c_[np.cos(2*a), np.sin(2*a)]; c = np.linalg.lstsq(M, R, rcond=None)[0]
    c = gaussian_filter1d(c, 5/DZ, axis=1); Ov = M @ c; R1 = R - Ov
    # handle dip: mean shape vs angle-from-handle-line, per slice, smoothed 5 mm (only if handles)
    Dp = np.zeros_like(R)
    if v['hline'] is not None:
        psi = abs(np.degrees((a - np.radians(v['hline']) + np.pi/2) % np.pi - np.pi/2))
        for lo in range(0, 90, 10):
            s = (psi >= lo) & (psi < lo + 10)
            if s.any(): Dp[s] = gaussian_filter1d(R1[s].mean(0), 5/DZ)[None]
        Dp -= Dp.mean(0)[None]
    Rest = R1 - Dp
    # profile: mean radius against a smooth curve
    from scipy.interpolate import make_lsq_spline
    def fair(knot):
        nk = max(int((z.max()-z.min())/knot), 1); t = np.r_[[z[0]]*4, np.linspace(z[0], z[-1], nk+1)[1:-1], [z[-1]]*4]
        return make_lsq_spline(z, r0, t, k=3)(z)
    f10, f20 = fair(10.0), fair(20.0)
    bumps = np.sqrt(np.mean((r0 - f10)**2)); waves = np.sqrt(np.mean((f10 - f20)**2))
    PROF[n] = (z, r0 - f10, f10 - f20)
    parts = [np.sqrt(np.mean(Ov**2)), np.sqrt(np.mean(Dp**2)), np.sqrt(np.mean(Rest**2)), bumps, waves]
    tot = np.sqrt(sum(p**2 for p in parts)); rows.append((n, parts, tot))
    print(f"{n:18s} | {parts[0]*1e3:4.0f} | {parts[1]*1e3:5.0f} | {parts[2]*1e3:5.0f} | {parts[3]*1e3:5.0f} | {parts[4]*1e3:5.0f} | {tot*1e3:5.0f}")
json.dump([(n, [p*1e3 for p in pp], t*1e3) for n, pp, t in rows], open(WORK + '/budget.json', 'w'))

