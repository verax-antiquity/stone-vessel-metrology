from stonevessel.paths import ANALYSIS as _A, WORK as _W
import sys; sys.path.insert(0, _A + '/machines/p3')
import numpy as np, wrap_fit as w
from scipy.optimize import least_squares
for n in (18, 20):
    p = w.fit(n, False); base = w.report(p)
    _, _, _, K = w.chain(p); rk = w.runs(K)
    best = None
    for combo in range(2 ** len(rk)):
        dirs = [1 if (combo >> i) & 1 else -1 for i in range(len(rk))]
        q = p.copy()
        for wt in (10, 100, 1000):
            q = least_squares(w.resid, q, args=(True, dirs, wt), method='trf', x_scale='jac', max_nfev=1500).x
        r = w.report(q)
        if r['switches'] == base['switches'] and (best is None or r['rms_um'] < best[0]['rms_um']): best = (r, dirs)
    r, dirs = best
    print(n, 'free', round(base['rms_um'], 1), 'setups', base['rows'], '| wrap-constrained', round(r['rms_um'], 1), 'max', round(r['max_um']), 'setups', r['rows'], 'dirs', dirs, [round(x, 1) for x in r['R']], flush=True)
