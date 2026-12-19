"""Find damage (chips, dents) on the outer wall so it can be left out of the precision numbers.
Per scan (oor grid: meridians x heights, handle zones already excluded):
  1 per height, robust fit of angular harmonics k=0..4 (iteratively reweighted, so chips do not pull it);
  2 residual e; noise s = 1.48*MAD(e);
  3 damage = connected cells with e < -max(4 s, 0.1 mm), area >= 4 cells, grown by 1 cell (chips are holes:
    material missing); 'bumps' = e > +max(4 s, 0.1 mm) (adhesions or scan blobs), reported separately.
Then the precision numbers (out-of-round rms, oval, fine remainder) with and without the damage cells.
Check: on jars with two captures, the damage maps should land on the same place."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK, ANALYSIS
import numpy as np, json, sys, glob, os
sys.path.insert(0, WORK); sys.path.insert(0, ANALYSIS + '/oor')
from scipy.ndimage import label, binary_dilation, gaussian_filter1d
S = WORK + '/oor/'; DZ = 0.25

def load(n):
    d = json.load(open(S + n + '.json')); z = np.array(d['z']); a = np.array(d['ang'])
    P = np.array([[np.nan if v is None else v for v in r] for r in d['P']], float)
    if P.shape[0] != len(a): P = P.T
    keep = np.isfinite(P).mean(1) > 0.5; a, P = a[keep], P[keep]; o = np.argsort(a)
    return z, a[o], P[o]

def fit(z, a, P, K=4, mask=None):
    M = np.c_[[np.ones_like(a)] + [f(k*a) for k in range(1, K+1) for f in (np.cos, np.sin)]].T
    E = np.full_like(P, np.nan); C = []
    for j in range(P.shape[1]):
        y = P[:, j]; ok = np.isfinite(y) & (True if mask is None else ~mask[:, j])
        if ok.sum() < 2*K+6: C.append(None); continue
        w = np.ones(ok.sum())
        for _ in range(6):
            c = np.linalg.lstsq(M[ok] * w[:, None], y[ok] * w, rcond=None)[0]; r = y[ok] - M[ok] @ c
            s = 1.48*np.median(abs(r)) + 1e-6; w = 1/np.sqrt(1 + (r/(2.5*s))**2)   # Cauchy-ish weights
        E[:, j] = y - M @ c; C.append(c)
    return E, C

def damage(n):
    z, a, P = load(n); E, C = fit(z, a, P); s = 1.48*np.nanmedian(abs(E)); t = max(4*s, 0.1)
    out = {}
    for tag, sel in (('chips', E < -t), ('bumps', E > t)):
        lab, k = label(sel); keep = np.zeros_like(sel)
        for i in range(1, k+1):
            if (lab == i).sum() >= 4: keep |= lab == i
        out[tag] = binary_dilation(keep) & np.isfinite(E)
    return z, a, P, E, s, out

def precision(z, a, P, mask):
    """oor rms (k>=2 after centring), oval amplitude, fine remainder rms (5 mm high-pass), mask excluded."""
    Q = P.copy(); Q[mask] = np.nan
    M1 = np.c_[np.ones_like(a), np.cos(a), np.sin(a)]; M2 = np.c_[np.cos(2*a), np.sin(2*a)]
    R = np.full_like(Q, np.nan); ov = []
    for j in range(Q.shape[1]):
        ok = np.isfinite(Q[:, j])
        if ok.sum() < 12: continue
        c = np.linalg.lstsq(M1[ok], Q[ok, j], rcond=None)[0]; r = Q[ok, j] - M1[ok] @ c
        o = np.linalg.lstsq(M2[ok], r, rcond=None)[0]; ov.append(np.hypot(*o)); R[ok, j] = r - M2[ok] @ o
    F = np.where(np.isfinite(R), R, 0); W = gaussian_filter1d(np.isfinite(R).astype(float), 5/DZ, axis=1)
    fine = R - gaussian_filter1d(F, 5/DZ, axis=1) / np.maximum(W, 1e-6)
    return dict(oor_um=np.sqrt(np.nanmean(R**2))*1e3, oval_um=np.median(ov)*1e3, fine_um=np.sqrt(np.nanmean(fine**2))*1e3)

if __name__ == '__main__':
    res = {}
    print(f"{'scan':22s} noise um | chips % area, deepest um | bumps % | oor rms um all -> clean | oval um | fine um")
    for f in sorted(glob.glob(S + '*.json')):
        n = os.path.basename(f)[:-5]
        if n.startswith(('SYN', 'MASK')) or n.endswith(('B',)) : continue
        try: z, a, P, E, s, D = damage(n)
        except Exception as e: print(n, 'fail', e); continue
        fin = np.isfinite(P); c, b = D['chips'], D['bumps']
        p0 = precision(z, a, P, np.zeros_like(c)); p1 = precision(z, a, P, c | b)
        deep = np.nanmin(np.where(c, E, np.nan))*1e3 if c.any() else 0
        res[n] = dict(noise=s*1e3, chips=100*c.sum()/fin.sum(), bumps=100*b.sum()/fin.sum(), deep=deep, p0=p0, p1=p1,
                      chip_z=float(np.mean(z[np.where(c)[1]])) if c.any() else None, zr=[float(z.min()), float(z.max())])
        print(f"{n:22s} {s*1e3:6.0f}   | {res[n]['chips']:5.1f}  {deep:7.0f}        | {res[n]['bumps']:5.1f}   | "
              f"{p0['oor_um']:5.0f} -> {p1['oor_um']:5.0f}        | {p0['oval_um']:4.0f} -> {p1['oval_um']:4.0f} | {p0['fine_um']:4.0f} -> {p1['fine_um']:4.0f}")
    json.dump(res, open(ANALYSIS + '/damage/damage.json', 'w'), indent=1)
