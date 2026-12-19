"""Blended-switching test. Three profile models with K settings each, fitted to the median body outline:
  ARCS    K constant-curvature pieces, tangent joins, instant switch          (2K+2 params)
  BLEND   same, but each switch is a linear ramp of curvature of width w     (2K+3 params)
          (two generators mixed with weights summing to 1 over the ramp)
  SMOOTH  curvature a cubic spline of arc length                             (2K+2 params)
Plus a control: the jar's own SMOOTH K=4 fit + its own leftover shifted half-way along the profile, put through the same
fits. If BLEND/ARCS beat SMOOTH on the real jar by more than on the control, the outline has flat-curvature
stretches (switching). Ramp width relative to piece length says how sharp the switches are."""
import sys, json, numpy as np
from scipy.optimize import least_squares
from stonevessel.switch import profile_of, fit_switched, fit_smooth, _curve, _start, _kinit, DZ
from scipy.interpolate import CubicSpline

def fit_blend(zs, r, K, tries=6, seed=0):
    rng = np.random.default_rng(seed); x0, th0 = _start(zs, r)
    L0 = np.sum(np.hypot(np.diff(zs), np.diff(r))) * 1.02
    def model(p):
        L = p[2]; ks = p[3:3 + K]; fr = np.sort(np.clip(p[3 + K:3 + 2*K - 1], 0, 1)); w = max(p[-1], 1e-3) * L
        def kf(s):
            k = np.full_like(s, ks[0])
            for i, c in enumerate(fr * L): k += (ks[i+1] - ks[i]) * np.clip((s - c + w/2) / w, 0, 1)
            return k
        return _curve(p[0], p[1], L, kf, zs)
    def res(p):
        m = model(p)
        if m is None: return np.full(len(zs), 50.0)
        d = r - m; d[np.isnan(d)] = 50.0; return d
    best = None
    for t in range(tries):
        fr = np.sort(rng.uniform(.1, .9, K - 1)) if t else np.linspace(0, 1, K + 1)[1:-1]
        k0 = _kinit(zs, r, L0, np.r_[0, fr, 1]); w0 = [0.02, 0.1, 0.25][t % 3]
        p0 = np.r_[x0, th0, L0, k0, fr, w0]
        lb = np.r_[x0 - 3, th0 - .5, .9 * L0, [-.3] * K, [0] * (K - 1), 0.005]
        ub = np.r_[x0 + 3, th0 + .5, 1.6 * L0, [.3] * K, [1] * (K - 1), 0.6]
        f = least_squares(res, np.clip(p0, lb + 1e-9, ub - 1e-9), bounds=(lb, ub), x_scale="jac", max_nfev=3000)
        if best is None or f.cost < best.cost: best = f
    fr = np.sort(np.clip(best.x[3 + K:3 + 2*K - 1], 0, 1)); gaps = np.diff(np.r_[0, fr, 1])
    return dict(rms=float(np.sqrt(np.mean(best.fun ** 2))), ramp_frac=float(best.x[-1]), min_piece=float(gaps.min()))

def run(zs, r, Kmax=4):
    out = {}
    for K in range(2, Kmax + 1):
        a = fit_switched(zs, r, K, tries=6); b = fit_blend(zs, r, K); s = fit_smooth(zs, r, K)
        out[K] = dict(arcs=a['rms']*1e3, blend=b['rms']*1e3, smooth=s['rms']*1e3, ramp=b['ramp_frac'], minpiece=b['min_piece'])
    return out

def smooth_curve(zs, r, K=4):
    nk = 2*K - 1; x0, th0 = _start(zs, r); L0 = np.sum(np.hypot(np.diff(zs), np.diff(r))) * 1.02
    def model(p):
        cs = CubicSpline(np.linspace(0, 1, nk), p[3:]); return _curve(p[0], p[1], p[2], lambda s: cs(s / p[2]), zs)
    def res(p):
        m = model(p)
        if m is None: return np.full(len(zs), 50.0)
        d = r - m; d[np.isnan(d)] = 50.0; return d
    p0 = np.r_[x0, th0, L0, _kinit(zs, r, L0, np.linspace(0, 1, nk + 1))]
    lb = np.r_[x0 - 3, th0 - .5, .9 * L0, [-.3] * nk]; ub = np.r_[x0 + 3, th0 + .5, 1.6 * L0, [.3] * nk]
    f = least_squares(res, np.clip(p0, lb + 1e-9, ub - 1e-9), bounds=(lb, ub), x_scale="jac", max_nfev=3000)
    return model(f.x)

if __name__ == '__main__':
    path, out = sys.argv[1], sys.argv[2]
    zs, prof = profile_of(path); r = np.median(prof, 0)
    scat = float(np.median(np.std(prof - prof.mean(1, keepdims=True) - (r - r.mean()), axis=1)))
    real = run(zs, r)
    sm = smooth_curve(zs, r); ok = np.isfinite(sm)
    e = (r - sm)[ok]; noise = np.roll(e - e.mean(), len(e) // 2)   # the jar's own leftover, shifted half-way
    ctrl = run(zs[ok], sm[ok] + noise)
    res = dict(name=path.split('/')[-1][:-4], scatter_um=scat * 1e3, real=real, control=ctrl)
    json.dump(res, open(out, 'w')); print(json.dumps(res))
