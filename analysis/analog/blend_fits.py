"""Do mechanisms hand over gradually? Curve models built from curvature k(s) along the profile length s:
  chain   : k constant on n pieces, jumps at joints (radius bar, n settings)            3 + 2n settings
  blend1  : same, each jump smoothed over one shared width w (even polishing)          + 1
  blendN  : each joint has its own width (summing mechanism handing over)              + (n - 1)
  spiral  : k changes linearly within each piece and is continuous (sliding pivot)     3 + (n+1) + n
Fitted to the angle-averaged profile; residual = distance from each data point to the curve."""
import os, sys, json, numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from profile_fits import profile
from pivot_steps import fit as arc_fit
NS = 3000

def curve(x0, y0, t0, s, k):
    th = t0 + np.r_[0, np.cumsum(0.5 * (k[1:] + k[:-1]) * np.diff(s))]
    ds = np.diff(s); x = x0 + np.r_[0, np.cumsum(np.cos(0.5 * (th[1:] + th[:-1])) * ds)]
    y = y0 + np.r_[0, np.cumsum(np.sin(0.5 * (th[1:] + th[:-1])) * ds)]
    return np.c_[x, y]

def k_chain(s, ks, Ls, widths):
    e = np.cumsum(np.abs(Ls))[:-1]; k = np.full_like(s, ks[0])
    for j, (a, b) in enumerate(zip(ks[:-1], ks[1:])):
        w = max(abs(widths[j]), 1e-3); k += (b - a) * 0.5 * (1 + np.tanh((s - e[j]) / w))
    return k

def build(kind, p, n):
    x0, y0, t0 = p[:3]
    if kind == 'spiral':
        kn = p[3:3 + n + 1]; Ls = np.abs(p[4 + n:4 + 2 * n]); s = np.linspace(0, Ls.sum(), NS)
        return curve(x0, y0, t0, s, np.interp(s, np.r_[0, np.cumsum(Ls)], kn))
    ks, Ls = p[3:3 + 2 * n:2], np.abs(p[4:4 + 2 * n:2]); s = np.linspace(0, Ls.sum(), NS)
    if kind == 'chain': w = [1e-3] * (n - 1)
    elif kind == 'blend1': w = [p[3 + 2 * n]] * (n - 1)
    else: w = p[3 + 2 * n:3 + 2 * n + n - 1]
    return curve(x0, y0, t0, s, k_chain(s, ks, Ls, w))

def fit(kind, z, r, n, p_arc):
    pts = np.c_[r, z]
    if kind == 'spiral':
        ks, Ls = p_arc[3::2], np.abs(p_arc[4::2]); kn = np.r_[ks[0], 0.5 * (ks[1:] + ks[:-1]), ks[-1]]
        p0 = np.r_[p_arc[:3], kn, Ls]
    def res(p):
        c = build(kind, p, n); d, _ = cKDTree(c).query(pts)
        return np.r_[d, np.hypot(*(c[0] - pts[0])), np.hypot(*(c[-1] - pts[-1]))]
    starts = [p0] if kind == 'spiral' else [np.r_[p_arc, [w] * {'chain': 0, 'blend1': 1, 'blendN': n - 1}[kind]] for w in ((0.5, 3.0, 8.0) if kind != 'chain' else (0,))]
    best = (np.inf, None)
    for q in starts:
        f = least_squares(res, q, x_scale='jac', max_nfev=600); v = np.sqrt(np.mean(f.fun[:-2] ** 2))
        if v < best[0]: best = (v, f.x)
    return best

if __name__ == '__main__':
    n = 4; out = {}
    print(f"n = {n} pieces. RMS um (settings). Widths = fitted hand-over length at each joint, mm.")
    print(f"{'vessel':15s} {'chain':>10s} {'blend1':>10s} {'blendN':>10s} {'spiral':>10s} {'chain n=5':>10s} | widths blendN")
    for name in sys.argv[1:]:
        z, r = profile(name)
        _, pa = arc_fit(z, r, n); r5, _ = arc_fit(z, r, n + 1)
        R = {k: fit(k, z, r, n, pa) for k in ('chain', 'blend1', 'blendN', 'spiral')}
        npar = {'chain': 3 + 2 * n, 'blend1': 4 + 2 * n, 'blendN': 2 + 3 * n, 'spiral': 4 + 2 * n}
        wN = np.abs(R['blendN'][1][3 + 2 * n:]); w1 = abs(R['blend1'][1][3 + 2 * n])
        kk = R['blendN'][1][3:3 + 2 * n:2]; depth = 0.41 * np.abs(np.diff(kk)) * wN ** 2   # polish depth a blend needs, mm
        g = lambda k: f"{R[k][0]*1e3:6.1f}({npar[k]:2d})"
        print(f"{name:15s} {g('chain')} {g('blend1')} {g('blendN')} {g('spiral')} {r5*1e3:6.1f}({3+2*(n+1):2d}) | "
              + ' '.join(f'{w:5.1f}' for w in wN) + f"  (shared {w1:.1f}) | depth um " + ' '.join(f'{x*1e3:5.1f}' for x in depth), flush=True)
        out[name] = {k: dict(rms=float(R[k][0]), p=R[k][1].tolist()) for k in R} | dict(chain5=float(r5), wN=wN.tolist(), w1=float(w1), depth=depth.tolist())
    tag = os.environ.get('TAG', '')
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f'blend_fits{tag}.json'), 'w'), indent=1)
