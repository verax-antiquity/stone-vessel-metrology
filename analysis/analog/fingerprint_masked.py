"""Re-score UnchartedX scans with the lip, neck and base cropped (keep 8%-80% of height).
Radius = median over angles, which already rejects handles (they cover <25% of angles).
Also reports 'bump': median over heights of the largest departure (mm) from an off-centre + oval
(cos/sin 1theta, 2theta) fit, to show whether a scan is rough at every height or only locally."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, numpy as np
ns = {'__file__': __file__.replace('_masked', '')}; exec(open(ns['__file__']).read().split('def synth')[0], ns); metrics = ns['metrics']
S = _W + '/oor/'
L = ['name       height kept     step  ripple um  period   bump mm (median, worst)']
for n in ['Vase', 'Vase-5', 'vase-5-WM', 'Vase-2', 'Vase-3', 'Vase-1']:
    d = json.load(open(S + n + '.json'))
    P = np.array([[np.nan if v is None else v for v in r] for r in d['P']], float).T; z = np.array(d['z'])
    th = np.radians(d['ang']); A = np.c_[np.ones(len(th)), np.cos(th), np.sin(th), np.cos(2*th), np.sin(2*th)]
    lo, hi = z.min() + 0.08*np.ptp(z), z.min() + 0.80*np.ptp(z); m = (z >= lo) & (z <= hi)
    bump = []
    for i in np.flatnonzero(m):
        f = np.isfinite(P[i])
        if f.sum() > 8: bump.append(np.max(np.abs(P[i][f] - A[f] @ np.linalg.lstsq(A[f], P[i][f], rcond=None)[0])))
    r = np.nanmedian(P[m], 1); g = np.isfinite(r); st, rp, pe = metrics(z[m][g], r[g])
    L.append(f'{n:9s} {lo:6.1f}-{hi:5.1f} mm  {st:5.2f}  {rp:8.1f}  {pe:7.1f}   {np.median(bump):.2f}, {np.max(bump):.2f}')
print('\n'.join(L)); open('fingerprint_masked.txt', 'w').write('\n'.join(L) + '\n')
