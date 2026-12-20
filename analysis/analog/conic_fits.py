"""Is the main body section an ellipse (string and two pins: few settings) rather than a circle (radius bar)?
For each window covering 40% / 60% of the profile length (slid along it), fit a circle (3 settings) and a
general conic (5 settings) by geometric distance. Report the best window's RMS for each, and the
conic's shape (ellipse / hyperbola, axis ratio)."""
import os, sys, json, numpy as np
from scipy.optimize import least_squares
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from profile_fits import profile
from pivot_steps import fit as arc_fit

def circ_fit(q):
    A = np.c_[2 * q, np.ones(len(q))]; b = (q ** 2).sum(1); cx, cy, c = np.linalg.lstsq(A, b, rcond=None)[0]
    R = np.sqrt(max(c + cx ** 2 + cy ** 2, 1e-9))
    f = least_squares(lambda p: np.hypot(q[:, 0] - p[0], q[:, 1] - p[1]) - p[2], [cx, cy, R])
    return np.sqrt(np.mean(f.fun ** 2))

def ellipse_pts(p, m=8000):
    cx, cy, a, b, t = p; u = np.linspace(-np.pi, np.pi, m)
    return np.c_[cx + a * np.cos(u) * np.cos(t) - b * np.sin(u) * np.sin(t), cy + a * np.cos(u) * np.sin(t) + b * np.sin(u) * np.cos(t)]

def ell_fit(q):
    """General conic A x2 + B xy + C y2 + D x + E y + F = 0, fitted by Sampson distance (first-order geometric
    distance), started from the best circle. Returns rms and (cx, cy, a, b, angle) when it is an ellipse."""
    m = q.mean(0); sc = np.ptp(q, 0).max(); x, y = ((q - m) / sc).T
    A0 = np.c_[2 * x, 2 * y, np.ones_like(x)]; cx, cy, c = np.linalg.lstsq(A0, x ** 2 + y ** 2, rcond=None)[0]
    p0 = np.array([1, 0, 1, -2 * cx, -2 * cy, -c])        # the circle as a conic
    def res(p):
        A, B, C, D, E, F = p
        f = A * x * x + B * x * y + C * y * y + D * x + E * y + F
        g = np.hypot(2 * A * x + B * y + D, B * x + 2 * C * y + E)
        return f / np.maximum(g, 1e-12) * sc
    def norm(p): return p / np.linalg.norm(p)
    f = least_squares(lambda p: np.r_[res(p), 1e3 * (np.linalg.norm(p) - np.linalg.norm(p0))], p0, x_scale='jac', max_nfev=2000)
    A, B, C, D, E, F = f.x; rms = np.sqrt(np.mean(res(f.x) ** 2))
    disc = B * B - 4 * A * C
    if disc < 0:
        M = np.array([[A, B / 2], [B / 2, C]]); ev = np.linalg.eigvalsh(M)
        c0 = np.linalg.solve(2 * M, [-D, -E]); k = -(F + 0.5 * np.dot([D, E], c0))
        ax = np.sqrt(np.abs(k / ev)) * sc; shape = (c0[0] * sc + m[0], c0[1] * sc + m[1], ax.max(), ax.min(), 0.0)
    else: shape = (0, 0, np.inf, 1.0, 0.0)               # hyperbola or parabola
    return rms, shape

if __name__ == '__main__':
    out = {}
    print(f"{'vessel':15s} {'window':>6s} {'circle(3)':>9s} {'ellipse(5)':>10s} {'2 arcs(7)':>9s} {'axis ratio':>10s}")
    for name in sys.argv[1:]:
        z, r = profile(name); q = np.c_[r, z]; s = np.r_[0, np.cumsum(np.hypot(np.diff(r), np.diff(z)))]
        out[name] = {}
        for frac in (0.4, 0.6):
            W = frac * s[-1]; best = None
            for a in np.linspace(0, s[-1] - W, 7):
                m = (s >= a) & (s <= a + W); c = circ_fit(q[m]); e, p = ell_fit(q[m])
                if best is None or e < best[1]: best = (c, e, p, a, m)
            c, e, p, a, m = best; a2 = arc_fit(z[m], r[m], 2)[0]; ar = p[2] / p[3] if np.isfinite(p[2]) else np.inf
            out[name][frac] = dict(circle=c, ellipse=e, two_arcs=a2, ratio=ar, start=a)
            print(f"{name:15s} {frac:6.1f} {c*1e3:9.1f} {e*1e3:10.1f} {a2*1e3:9.1f} {ar:10.2f}", flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), f"conic_fits{os.environ.get('TAG', '')}.json"), 'w'), indent=1, default=float)
