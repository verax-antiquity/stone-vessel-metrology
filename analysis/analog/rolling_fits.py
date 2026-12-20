"""Rolling and unwinding mechanisms on the same body windows as conic_fits (read from conic_fits.json):
  trochoid : point on a rolling wheel, x = a(t - e sin t), y = a(1 - e cos t); + turn + shift = 5 settings
  involute : string unwound from a drum, x = a(cos t + t sin t), y = a(sin t - t cos t); + turn + shift = 4
Compared with the circle (3), ellipse (5) and 2 joined arcs (7) on that window."""
import os, sys, json, numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from profile_fits import profile
here = os.path.dirname(os.path.abspath(__file__))

def place(xy, th, cx, cy):
    c, s = np.cos(th), np.sin(th); return np.c_[cx + c * xy[:, 0] - s * xy[:, 1], cy + s * xy[:, 0] + c * xy[:, 1]]
def troch(p):
    a, e, th, cx, cy = p; t = np.linspace(0, 2 * np.pi, 8000)
    return place(np.c_[a * (t - e * np.sin(t)), a * (1 - e * np.cos(t))], th, cx, cy)
def invol(p):
    a, th, cx, cy = p; t = np.linspace(0, 6, 8000)
    return place(np.c_[a * (np.cos(t) + t * np.sin(t)), a * (np.sin(t) - t * np.cos(t))], th, cx, cy)

def fit(q, fn, starts):
    best = np.inf
    for p0 in starts:
        try: f = least_squares(lambda p: cKDTree(fn(p)).query(q)[0], p0, x_scale='jac', max_nfev=300)
        except Exception: continue
        best = min(best, np.sqrt(np.mean(f.fun ** 2)))
    return best

if __name__ == '__main__':
    cf = {}
    for t in ('_a', '_b'): cf.update(json.load(open(f'{here}/conic_fits{t}.json')))
    print(f"{'vessel':15s} {'window':>6s} {'circle(3)':>9s} {'involute(4)':>11s} {'ellipse(5)':>10s} {'trochoid(5)':>11s} {'2 arcs(7)':>9s}")
    out = {}
    keep = sys.argv[1:] or list(cf)
    for name, wins in [(k, v) for k, v in cf.items() if k in keep]:
        z, r = profile(name); q = np.c_[r, z]; s = np.r_[0, np.cumsum(np.hypot(np.diff(r), np.diff(z)))]
        out[name] = {}
        for frac, w in wins.items():
            m = (s >= w['start']) & (s <= w['start'] + float(frac) * s[-1]); qq = q[m]
            c0 = qq.mean(0); span = np.ptp(qq, 0).max()
            ts = [[a, e, th, c0[0] + dx, c0[1] + dy] for a in (span / 2, span) for e in (0.5, 1.0) for th in (0, np.pi / 2, np.pi, -np.pi / 2) for dx, dy in ((-span, 0), (0, -span))]
            iv = [[a, th, c0[0] + dx, c0[1] + dy] for a in (span / 8, span / 3) for th in np.linspace(0, 2 * np.pi, 6, endpoint=False) for dx, dy in ((-span, 0), (0, -span), (-span, -span))]
            rt, ri = fit(qq, troch, ts), fit(qq, invol, iv)
            out[name][frac] = dict(trochoid=rt, involute=ri)
            print(f"{name:15s} {frac:>6s} {w['circle']*1e3:9.1f} {ri*1e3:11.1f} {w['ellipse']*1e3:10.1f} {rt*1e3:11.1f} {w['two_arcs']*1e3:9.1f}", flush=True)
    json.dump(out, open(f"{here}/rolling_fits{os.environ.get('TAG', '')}.json", 'w'), indent=1)
