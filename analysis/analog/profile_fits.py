"""Profile fits: can each vessel's side profile r(z) be described by a mechanism with few settings?
Profile = radius averaged over all angles at each height (removes the oval). Models:
  sines  : r(z) = sum of cosine terms over the body height (harmonic-synthesiser style), K+1 settings
  arcs   : a chain of n circular arcs joined smoothly (radius bar / compass), 3 + 2n settings
  spline : generic cubic spline with m inside knots (no mechanism), m + 4 settings (the yardstick)
Noise floor = RMS left after a very flexible spline (knots every 2 mm).
Reports, per family, the fewest settings that bring the RMS within 1.5x the floor (or within 3 um of it)."""
import json, os, sys, numpy as np
from scipy.interpolate import LSQUnivariateSpline
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
S = __import__('stonevessel.paths', fromlist=['WORK']).WORK

def profile(n):
    d = json.load(open(f'{S}/oor/{n}.json')); z = np.array(d['z'], float)
    P = np.array([[np.nan if v is None else v for v in r] for r in d['P']], float)
    if P.shape[1] != len(z): P = P.T
    r = np.nanmedian(P, 0); k = np.isfinite(r) & (np.sum(np.isfinite(P), 0) > 0.5 * P.shape[0])
    return z[k], r[k]

def spline_rms(z, r, m):
    t = np.linspace(z[0], z[-1], m + 2)[1:-1]
    try: return np.sqrt(np.mean((LSQUnivariateSpline(z, r, t, k=3)(z) - r) ** 2))
    except Exception: return np.nan

def sines_rms(z, r, K):
    u = (z - z[0]) / (z[-1] - z[0])
    X = np.cos(np.pi * np.outer(u, np.arange(K + 1)))
    c = np.linalg.lstsq(X, r, rcond=None)[0]; return np.sqrt(np.mean((X @ c - r) ** 2))

def arc_chain(p, n, ns=4000):
    r0, z0, th = p[:3]; ks, Ls = p[3::2], np.abs(p[4::2])
    s = np.linspace(0, Ls.sum(), ns); edges = np.r_[0, np.cumsum(Ls)]
    out = np.empty((ns, 2)); x, y, t = r0, z0, th; j = 0
    for i in range(n):
        m = (s >= edges[i]) & (s <= edges[i + 1]); ds = s[m] - edges[i]; k = ks[i]
        if abs(k) < 1e-9: xs, ys = x + ds * np.cos(t), y + ds * np.sin(t)
        else: xs, ys = x + (np.sin(t + k * ds) - np.sin(t)) / k, y - (np.cos(t + k * ds) - np.cos(t)) / k
        out[m] = np.c_[xs, ys]; L = Ls[i]
        if abs(k) < 1e-9: x, y = x + L * np.cos(t), y + L * np.sin(t)
        else: x, y = x + (np.sin(t + k * L) - np.sin(t)) / k, y - (np.cos(t + k * L) - np.cos(t)) / k
        t = t + k * L
    return out

def arcs_rms(z, r, n):
    pts = np.c_[r, z]
    best = np.inf
    cum = np.r_[0, np.cumsum(np.hypot(np.diff(r), np.diff(z)))]
    for split in ('z', 'arc'):
        if split == 'z': seg = np.array_split(np.arange(len(z)), n)
        else: seg = [np.where((cum >= a) & (cum <= b))[0] for a, b in zip(np.linspace(0, cum[-1], n + 1)[:-1], np.linspace(0, cum[-1], n + 1)[1:])]
        best = min(best, _arcs_fit(pts, seg, n, z, r))
    return best

def _arcs_fit(pts, seg, n, z, r):
    th0 = np.arctan2(z[min(5, len(z)-1)] - z[0], r[min(5, len(z)-1)] - r[0]); p = [r[0], z[0], th0]
    for g in seg:
        q = pts[g]; L = np.sum(np.hypot(*np.diff(q, axis=0).T)) if len(g) > 1 else 1.0
        if len(g) >= 3:
            A = np.c_[2 * q, np.ones(len(q))]; b = (q ** 2).sum(1); cx, cy, c = np.linalg.lstsq(A, b, rcond=None)[0]
            R = np.sqrt(max(c + cx ** 2 + cy ** 2, 1e-9)); k = 1 / R if R < 1e4 else 0.0
            d = q[-1] - q[0]; side = np.sign(d[0] * (cy - q[0, 1]) - d[1] * (cx - q[0, 0])) or 1
            k *= side
        else: k = 0.0
        p += [k, L]
    def res(p):
        c = arc_chain(p, n); d, i = cKDTree(c).query(pts)
        end = np.r_[np.hypot(*(c[0] - pts[0])), np.hypot(*(c[-1] - pts[-1]))]   # chain must span the profile
        return np.r_[d, end]
    best = np.inf
    for scale in (1.0, 0.95, 1.05):
        p0 = np.array(p, float); p0[4::2] *= scale
        try:
            f = least_squares(res, p0, method='trf', x_scale='jac', max_nfev=400)
            best = min(best, np.sqrt(np.mean(f.fun[:-2] ** 2)))
        except Exception: pass
    return best

def first_ok(fn, rng, tgt):
    for k in rng:
        v = fn(k)
        if v <= tgt: return k, v
    return None, v

if __name__ == '__main__':
    names = sys.argv[1:]; B = (7, 11, 15)
    print(f"RMS (um) left after each model at a fixed number of settings {B}; floor = flexible-spline noise level")
    print(f"{'vessel':16s} {'H mm':>5s} {'floor':>5s} | {'sines':^20s} | {'arcs':^20s} | {'spline':^20s}")
    out = {}
    for n in names:
        if not os.path.exists(f'{S}/oor/{n}.json'): continue
        z, r = profile(n)
        floor = spline_rms(z, r, max(int((z[-1] - z[0]) / 2), 4))
        si = [sines_rms(z, r, b - 1) for b in B]; ar = [arcs_rms(z, r, (b - 3) // 2) for b in B]; sp = [spline_rms(z, r, b - 4) for b in B]
        g = lambda v: ' '.join(f'{x*1e3:6.1f}' for x in v)
        print(f"{n:16s} {z[-1]-z[0]:5.0f} {floor*1e3:5.1f} | {g(si)} | {g(ar)} | {g(sp)}", flush=True)
        out[n] = dict(H=float(z[-1]-z[0]), floor=float(floor), budgets=B, sines=si, arcs=ar, spline=sp)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'profile_fits.json'), 'w'), indent=1)
