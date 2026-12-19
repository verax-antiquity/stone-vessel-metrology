import sys, json, numpy as np
from scipy.ndimage import gaussian_filter1d
from stonevessel.template import profiles, DZ
out = {}
for f in sys.argv[2:]:
    n = f.rsplit('/',1)[-1][:-4]
    try:
        zs, P, ang = profiles(f)
        B = np.c_[np.ones_like(ang), np.cos(ang), np.sin(ang)]
        C, *_ = np.linalg.lstsq(B, P, rcond=None)
        A = np.c_[np.ones_like(zs), zs - zs.mean()]
        r = []
        for v in (C[1], C[2]):
            r.append(gaussian_filter1d(v - A @ np.linalg.lstsq(A, v, rcond=None)[0], 3/DZ) * 1e3)
        out[n] = dict(z=zs.tolist(), x=r[0].tolist(), y=r[1].tolist())
        print(n, 'ok', flush=True)
    except Exception as e:
        print(n, 'fail', e, flush=True)
json.dump(out, open(sys.argv[1], 'w'))
