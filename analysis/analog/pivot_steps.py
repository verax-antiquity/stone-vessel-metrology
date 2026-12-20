"""Do the radius-bar settings sit on steps?
Fit each profile as a chain of n smoothly joined arcs (n = 5 and 6). For each arc: radius R and pivot (centre)
position (rc, zc). Keep only arcs that are 'stable': an arc of the 6-arc fit whose radius matches (within 10%)
an arc of the 5-arc fit covering the same height. Then test for steps:
  within a vessel: are the radii simple multiples of one unit (any unit)?
  across vessels: do radii and pivot positions share a unit in mm?
Step score for unit u: |mean(exp(2 pi i x / u))|, maximised over u; compared with the same score for values
smeared by +-25% (destroys steps, keeps the spread). p = share of smeared sets scoring at least as high."""
import json, os, sys, numpy as np
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from profile_fits import profile, arc_chain
from scipy.optimize import least_squares
from scipy.spatial import cKDTree

def fit(z, r, n):
    pts = np.c_[r, z]; cum = np.r_[0, np.cumsum(np.hypot(np.diff(r), np.diff(z)))]
    best = (np.inf, None)
    for split in ('z', 'arc'):
        if split == 'z': seg = np.array_split(np.arange(len(z)), n)
        else:
            e = np.linspace(0, cum[-1], n + 1); seg = [np.where((cum >= a) & (cum <= b))[0] for a, b in zip(e[:-1], e[1:])]
        th0 = np.arctan2(z[5] - z[0], r[5] - r[0]); p = [r[0], z[0], th0]
        for g in seg:
            q = pts[g]; L = max(np.sum(np.hypot(*np.diff(q, axis=0).T)), 0.5)
            A = np.c_[2 * q, np.ones(len(q))]; b = (q ** 2).sum(1); cx, cy, c = np.linalg.lstsq(A, b, rcond=None)[0]
            R = np.sqrt(max(c + cx ** 2 + cy ** 2, 1e-9)); d = q[-1] - q[0]
            side = np.sign(d[0] * (cy - q[0, 1]) - d[1] * (cx - q[0, 0])) or 1
            p += [side / R if R < 1e4 else 0.0, L]
        def res(p):
            cc = arc_chain(p, n); dd, _ = cKDTree(cc).query(pts)
            return np.r_[dd, np.hypot(*(cc[0] - pts[0])), np.hypot(*(cc[-1] - pts[-1]))]
        for sc in (1.0, 0.95, 1.05):
            p0 = np.array(p, float); p0[4::2] *= sc
            try: f = least_squares(res, p0, x_scale='jac', max_nfev=400)
            except Exception: continue
            rms = np.sqrt(np.mean(f.fun[:-2] ** 2))
            if rms < best[0]: best = (rms, f.x)
    return best

def arcs(p, n):
    """radius, pivot (r, z), and height span of each arc"""
    r0, z0, t = p[:3]; x, y = r0, z0; out = []
    for i in range(n):
        k, L = p[3 + 2 * i], abs(p[4 + 2 * i])
        nx, ny = -np.sin(t), np.cos(t)
        cx, cy = (x + nx / k, y + ny / k) if abs(k) > 1e-9 else (np.inf, np.inf)
        if abs(k) < 1e-9: x2, y2 = x + L * np.cos(t), y + L * np.sin(t)
        else: x2, y2 = x + (np.sin(t + k * L) - np.sin(t)) / k, y - (np.cos(t + k * L) - np.cos(t)) / k
        out.append(dict(R=abs(1 / k) if abs(k) > 1e-9 else np.inf, rc=cx, zc=cy, z=(min(y, y2), max(y, y2)), L=L))
        x, y, t = x2, y2, t + k * L
    return out

def step_score(x, units):
    x = np.asarray(x, float)
    return max((abs(np.mean(np.exp(2j * np.pi * x / u))), u) for u in units)

def step_test(x, units, nnull=2000, rng=np.random.default_rng(1)):
    s, u = step_score(x, units)
    null = [step_score(np.asarray(x) * rng.uniform(0.75, 1.25, len(x)), units)[0] for _ in range(nnull)]
    return s, u, (1 + sum(v >= s for v in null)) / (nnull + 1)

if __name__ == '__main__':
    here = os.path.dirname(os.path.abspath(__file__)); out = {}
    for name in sys.argv[1:]:
        z, r = profile(name)
        f5, f6 = fit(z, r, 5), fit(z, r, 6)
        a5, a6 = arcs(f5[1], 5), arcs(f6[1], 6)
        stable = []
        for a in a6:
            mid = np.mean(a['z'])
            for b in a5:
                if b['z'][0] <= mid <= b['z'][1] and np.isfinite(a['R']) and abs(a['R'] - b['R']) / b['R'] < 0.10 and a['L'] > 3:
                    stable.append(a); break
        out[name] = dict(rms5=f5[0], rms6=f6[0], arcs6=a6, stable=stable)
        print(f"{name:14s} rms5 {f5[0]*1e3:5.1f} rms6 {f6[0]*1e3:5.1f} um | stable arcs {len(stable)}/6 | R mm: "
              + ' '.join(f"{a['R']:.1f}" for a in stable), flush=True)
    json.dump(out, open(f'{here}/pivot_steps.json', 'w'), indent=1, default=float)
