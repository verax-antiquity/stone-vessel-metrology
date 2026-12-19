"""UC15581 / UC15585: the two captures are registered into one frame (stonevessel/bowl.py), so they are
compared height by height with no shift or turn. Each slice has its own circle removed. Slices where
either capture is over 1 mm rms out of round (lug and base zones) are dropped.
Compared: oval (cos 2a, sin 2a per slice), handle-line dip (flanks 25-45 deg from the lug line minus the rest),
and the whole remainder map (oval removed, 5 mm high-pass), against wrong angles."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, numpy as np
from scipy.ndimage import gaussian_filter1d
S = WORK + '/oor/'
def load(n):
    d = json.load(open(S + n + '.json')); P = np.array([[np.nan if q is None else q for q in r] for r in d['P']], float)
    return np.array(d['z']), np.array(d['ang']), P
def resid(z, a, P):
    E = np.full_like(P, np.nan); rms = np.zeros(len(z))
    for j in range(len(z)):
        g = np.isfinite(P[:, j]); B = np.c_[np.ones(g.sum()), np.cos(a[g]), np.sin(a[g])]
        E[g, j] = P[g, j] - B @ np.linalg.lstsq(B, P[g, j], rcond=None)[0]; rms[j] = np.nanstd(E[:, j])
    return E, rms
for jar, h in (('UC15581', 174.0), ('UC15585', 179.0)):
    za, aa, Pa = load(jar + '-loB'); zb, ab, Pb = load(jar + '-l30B')
    lo, hi = max(za[0], zb[0]), min(za[-1], zb[-1]); g = np.arange(lo, hi, 0.25)
    Pa = np.array([np.interp(g, za, r) for r in Pa]); Pb = np.array([np.interp(g, zb, r) for r in Pb])
    Ea, ra = resid(g, aa, Pa); Eb, rb = resid(g, ab, Pb)
    keep = (ra < 1.0) & (rb < 1.0); g, Ea, Eb = g[keep], Ea[:, keep], Eb[:, keep]
    def oval(E, a):
        M = np.c_[np.cos(2*a), np.sin(2*a)]; return np.linalg.lstsq(M, E, rcond=None)[0]
    Oa, Ob = oval(Ea, aa), oval(Eb, ab)
    co = (Oa*Ob).sum() / np.sqrt((Oa**2).sum() * (Ob**2).sum())
    def dip(E, a):
        psi = np.abs(np.degrees((a - np.radians(h) + np.pi/2) % np.pi - np.pi/2))
        M = np.c_[np.cos(2*a), np.sin(2*a)]; R = E - M @ np.linalg.lstsq(M, E, rcond=None)[0]
        return gaussian_filter1d(R[(psi >= 25) & (psi <= 45)].mean(0) - R[psi > 45].mean(0), 8)
    Da, Db = dip(Ea, aa), dip(Eb, ab)
    def hp(E, a):
        M = np.c_[np.cos(2*a), np.sin(2*a)]; R = E - M @ np.linalg.lstsq(M, E, rcond=None)[0]
        return R - gaussian_filter1d(R, 20, axis=1)
    Ha, Hb = hp(Ea, aa), hp(Eb, ab)
    def corr(X, Y): x, y = X.ravel() - X.mean(), Y.ravel() - Y.mean(); return x @ y / np.sqrt((x @ x) * (y @ y))
    c0 = corr(Ha, Hb); wr = [corr(Ha, np.roll(Hb, k, 0)) for k in range(8, len(ab) - 8, 3)]
    oa = np.sqrt((Oa**2).sum(0)).mean()*1e3; ob = np.sqrt((Ob**2).sum(0)).mean()*1e3
    print(f"{jar}: heights {g[0]:.0f}-{g[-1]:.0f} mm kept {keep.sum()}/{len(keep)} slices; out-of-round {np.median(ra[keep])*1e3:.0f}/{np.median(rb[keep])*1e3:.0f} um")
    print(f"  oval {oa:.0f}/{ob:.0f} um, agreement {co:+.2f} | dip mean {Da.mean()*1e3:+.0f}/{Db.mean()*1e3:+.0f} um, agreement {np.corrcoef(Da, Db)[0,1]:+.2f}"
          f" | fine bumps {c0:+.2f} (wrong angles {np.mean(wr):+.2f} sd {np.std(wr):.2f})")
