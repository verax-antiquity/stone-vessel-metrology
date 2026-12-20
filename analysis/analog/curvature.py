"""Curvature along the profile: flat stretches with jumps (radius bar / compass) or smooth change (template, spline)?
Profile r(z) averaged over angle; smoothed as a parametric curve (r(s), z(s)) with a spline, knots every K mm of
length. Curvature k(s). Score: 'step-likeness' = share of total curvature change that happens in the steepest 10%
of the length. Piecewise-constant curvature gives a high share (changes bunch at joints); smooth change gives a
low share. Controls: synthetic profiles built from 4 true arcs, with the same noise and smoothing."""
import os, sys, json, numpy as np
from scipy.interpolate import LSQUnivariateSpline
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from profile_fits import profile, arc_chain

def curvature(z, r, K=4.0):
    s = np.r_[0, np.cumsum(np.hypot(np.diff(r), np.diff(z)))]
    t = np.arange(s[0] + K, s[-1] - K, K)
    fr, fz = LSQUnivariateSpline(s, r, t, k=5), LSQUnivariateSpline(s, z, t, k=5)
    ss = np.linspace(s[0] + 2, s[-1] - 2, 600)
    r1, z1, r2, z2 = fr(ss, 1), fz(ss, 1), fr(ss, 2), fz(ss, 2)
    return ss, (r1 * z2 - z1 * r2) / (r1 ** 2 + z1 ** 2) ** 1.5

def steplike(k):
    dk = np.abs(np.diff(k)); return np.sort(dk)[::-1][:max(1, len(dk) // 10)].sum() / dk.sum()

def synth(z, r, n=4, noise=0.002, rng=np.random.default_rng(0)):
    """true n-arc chain shaped like this profile, sampled like the data"""
    from pivot_steps import fit
    rms, p = fit(z, r, n); c = arc_chain(p, n, 8000)
    o = np.argsort(c[:, 1]); zz = np.interp(z, c[o, 1], c[o, 1]); rr = np.interp(z, c[o, 1], c[o, 0])
    return z, rr + rng.normal(0, noise, len(z))

if __name__ == '__main__':
    print(f"{'vessel':14s} {'step-likeness':>13s} {'same shape built from 4 true arcs':>34s}")
    out = {}
    for n in sys.argv[1:]:
        z, r = profile(n); s, k = curvature(z, r)
        zs, rs = synth(z, r); _, ks = curvature(zs, rs)
        out[n] = dict(step=steplike(k), synth=steplike(ks), s=s.tolist(), k=k.tolist())
        print(f"{n:14s} {steplike(k):13.2f} {steplike(ks):34.2f}", flush=True)
    json.dump(out, open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'curvature.json'), 'w'))
