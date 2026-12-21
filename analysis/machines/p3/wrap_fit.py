"""P3 'wrapping band' machine fitted to PV001's outline.
Model: a G1 chain of circular arcs (each arc starts tangent to the last: the band rule). Within each run of one
bending sign the radius must change monotonically (band wraps onto, or unwraps off, a row of pegs). At a change of
sign the band switches to the other peg row. Fits N arcs, reports rms error, pegs, switches.
Usage: python3 wrap_fit.py   (writes wrap_fit_Vase.json / .txt next to this file)"""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, sys, numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
W = _A + '/wholeprofile/'
D = np.array(json.load(open(W + 'analyse_Vase.json'))['ref'])          # (r, z), foot -> rim
s_d = np.r_[0, np.cumsum(np.hypot(*np.diff(D, axis=0).T))]; Ltot = s_d[-1]

def chain(p):
    """params: x0, z0, th0, then N log-lengths, then N curvatures -> dense points, joint points"""
    n = (len(p) - 3) // 2; x, z, th = p[0], p[1], p[2]
    e_ = np.exp(p[3:3 + n] - p[3:3 + n].max()); L = e_ / e_.sum() * Ltot; K = p[3 + n:]
    pts = [(x, z)]; joints = [(x, z, th)]
    for Li, k in zip(L, K):
        m = max(4, int(Li / 0.01)); s = np.linspace(0, Li, m + 1)[1:]
        if abs(k) < 1e-7: xs, zs = x + s * np.cos(th), z + s * np.sin(th)
        else: xs = x + (np.sin(th + k * s) - np.sin(th)) / k; zs = z - (np.cos(th + k * s) - np.cos(th)) / k
        pts += list(zip(xs, zs)); x, z, th = xs[-1], zs[-1], th + k * Li; joints.append((x, z, th))
    return np.array(pts), np.array(joints), L, K
p_scale = [1.0]

def runs(K):
    sg = np.sign(K); out = []; a = 0
    for i in range(1, len(K) + 1):
        if i == len(K) or sg[i] != sg[a]: out.append((a, i)); a = i
    return out

def at(p, sq):
    """model position at arc lengths sq (smooth in the parameters)"""
    n = (len(p) - 3) // 2; e_ = np.exp(p[3:3 + n] - p[3:3 + n].max()); L = e_ / e_.sum() * Ltot; K = p[3 + n:]
    x, z, th = p[0], p[1], p[2]; X = np.empty_like(sq); Z = np.empty_like(sq); e = np.r_[0, np.cumsum(L)]
    seg = np.clip(np.searchsorted(e, sq, side='right') - 1, 0, n - 1)
    starts = []
    for Li, k in zip(L, K):
        starts.append((x, z, th))
        if abs(k) < 1e-9: x, z = x + Li * np.cos(th), z + Li * np.sin(th)
        else: x, z = x + (np.sin(th + k * Li) - np.sin(th)) / k, z - (np.cos(th + k * Li) - np.cos(th)) / k
        th = th + k * Li
    st = np.array(starts); u = sq - e[seg]; k = K[seg]; x0, z0, t0 = st[seg].T
    kk = np.where(np.abs(k) < 1e-9, 1e-9, k)
    X = x0 + (np.sin(t0 + kk * u) - np.sin(t0)) / kk; Z = z0 - (np.cos(t0 + kk * u) - np.cos(t0)) / kk
    return np.c_[X, Z]

def resid(p, mono, dirs, w=2000.0):
    n = (len(p) - 3) // 2; K = p[3 + n:]
    r = list((at(p, s_d) - D).ravel())
    if mono:
        for (a, b), dr in zip(runs(K), dirs):
            ak = np.abs(K[a:b])
            if b - a > 1:
                v = np.diff(ak) * dr                      # dr=+1: |k| must increase (radius shrinks) along the run
                r += list(w * np.minimum(v, 0) * 10)
    return np.array(r)

def curv():
    from scipy.ndimage import gaussian_filter1d
    t = np.gradient(D, s_d, axis=0); ang = gaussian_filter1d(np.unwrap(np.arctan2(t[:, 1], t[:, 0])), 2)
    return np.gradient(ang, s_d)

def init(n):
    """breakpoints spaced evenly in integral of |k|^0.5 (more arcs where the outline bends hard); signed k per piece"""
    k = curv(); w = np.sqrt(np.abs(k)) + 0.05; c = np.r_[0, np.cumsum(0.5 * (w[1:] + w[:-1]) * np.diff(s_d))]
    edges = np.interp(np.linspace(0, c[-1], n + 1), c, s_d)
    t = np.gradient(D, s_d, axis=0); ang = np.unwrap(np.arctan2(t[:, 1], t[:, 0]))
    A = np.interp(edges, s_d, ang); L = np.diff(edges); K = np.diff(A) / L
    return np.r_[D[0], A[0], np.log(L), K]

def fit(n, mono):
    p = init(n)
    p = least_squares(resid, p, args=(False, []), method='trf', x_scale='jac', max_nfev=3000).x
    if not mono: return p
    for it in range(4):                                     # pick wrap direction per run, refit with the constraint
        _, _, _, K = chain(p)
        dirs = [1 if (b - a < 2 or np.polyfit(np.arange(b - a), np.abs(K[a:b]), 1)[0] >= 0) else -1 for a, b in runs(K)]
        p = least_squares(resid, p, args=(True, dirs), method='trf', x_scale='jac', max_nfev=3000).x
    return p

def report(p):
    P, J, L, K = chain(p); d, _ = cKDTree(P).query(D)
    rk = runs(K); viol = 0
    for a, b in rk:
        ak = np.abs(K[a:b])
        if b - a > 2 and not (np.all(np.diff(ak) >= -1e-6) or np.all(np.diff(ak) <= 1e-6)): viol += 1
    rows = 0
    for a, b in rk:                                   # greedy split of each run into monotone |R| stretches
        ak = np.abs(K[a:b]); i = 0
        while i < len(ak):
            j = i + 1; d0 = 0
            while j < len(ak):
                dd = np.sign(ak[j] - ak[j - 1])
                if d0 == 0: d0 = dd
                elif dd != 0 and dd != d0: break
                j += 1
            rows += 1; i = j
    return dict(rows=rows, rms_um=float(np.sqrt(np.mean(d**2)) * 1000), max_um=float(d.max() * 1000), arcs=len(K),
                runs=len(rk), switches=len(rk) - 1, nonmono_runs=viol,
                R=[float(1 / k) if abs(k) > 1e-9 else 1e9 for k in K], L=L.tolist(), joints=J.tolist())

if __name__ == '__main__':
    res = {}; lines = ['P3 wrapping-band fit to PV001 outline (136 mm, foot -> rim). G1 chain of arcs.']
    for n in [int(a) for a in (sys.argv[1:] or ['8', '10', '12', '14', '16', '20'])]:
        for mono in (False,):
            p = fit(n, mono); r = report(p); res[f'{n}_{"wrap" if mono else "free"}'] = r
            lines.append(f'N={n:2d} G1 chain: rms {r["rms_um"]:5.1f} um, max {r["max_um"]:6.1f} um, '
                         f'{r["switches"]} side switches; band set-ups needed (monotone stretches) {r["rows"]}')
            print(lines[-1], flush=True)
    json.dump(res, open(_A + '/machines/p3/wrap_fit_Vase.json', 'w'))
    open(_A + '/machines/p3/wrap_fit_Vase.txt', 'w').write('\n'.join(lines) + '\n')
