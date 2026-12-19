"""Machine fingerprints: simulated jars made by different methods vs the real scans, compared with the same metrics.

Metrics (on the out-of-round field after removing centre, oval k=2 and the handle pattern k=4; damage masked):
  rms3    rms of what is left (k >= 3 apart from 4), um
  slope   slope of log amplitude vs log k (k 3..40)
  Lz      vertical correlation length: height step (mm) at which the angular pattern's correlation with itself
          falls below 0.5 (how far up the jar one 'shape error' runs)
  peakN   strongest comb N (N, 2N, 3N) excess over the smooth spectrum
Models (error fields added to a perfect jar, sampled on a real jar's grid incl. its handle gaps):
  LATHE    fixed axis: tiny chatter (short in angle and height) + a fixed 5 um spindle oval
  MILL-N   user's idea: vertical passes, jar turned N stops; each pass = a flat facet over the whole height,
           with random depth error per pass (30 um) and index error (0.3 deg); then tumble polish
           (smoothing of facet edges, width 'pol' mm).  N = 12, 24, 48
  MILLSEG  as MILL-24 but each pass only covers one curve segment (3 segments up the jar, independent errors)
  HAND     random abrasion: field with amplitude ~ k^-1.1 around, correlated over 'Lz' mm in height (6, 15 mm)
  TEMPLATE profile board swept round: error identical at every angle (no out-of-round) + light hand finishing"""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK, ANALYSIS
import numpy as np, sys, glob, os, json, io, contextlib
sys.path.insert(0, ANALYSIS + '/damage'); sys.path.insert(0, ANALYSIS + '/oor')
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()):
    from damage import damage, load, S
from scipy.ndimage import gaussian_filter1d
K = np.arange(3, 41); rng = np.random.default_rng(1)

def metrics(z, a, F, step=2.0):
    """F: (angles x heights) radial error in mm, NaN allowed."""
    js = np.arange(0, F.shape[1], int(step / 0.25)); pats, amps = [], []
    for j in js:
        y = F[:, j]; ok = np.isfinite(y)
        if ok.sum() < 60: pats.append(None); continue
        aa = a[ok]; M = np.c_[np.ones_like(aa), np.cos(aa), np.sin(aa), np.cos(2*aa), np.sin(2*aa), np.cos(4*aa), np.sin(4*aa)]
        r = y[ok] - M @ np.linalg.lstsq(M, y[ok], rcond=None)[0]
        p = np.full(len(a), np.nan); p[ok] = r; pats.append(p)
        am = []
        for k in K:
            Mk = np.c_[np.ones_like(aa), np.cos(k*aa), np.sin(k*aa)]; c = np.linalg.lstsq(Mk, r, rcond=None)[0]; am.append(np.hypot(c[1], c[2]))
        amps.append(am)
    A = np.median(np.array(amps), 0); x, yl = np.log(K[K != 4]), np.log(A[K != 4]); slope = np.polyfit(x, yl, 1)[0]
    line = np.exp(np.polyval(np.polyfit(x, yl, 1), np.log(K))); exr = A / line
    comb = max(np.mean([exr[K == m][0] for m in (N, 2*N, 3*N) if m in K]) for N in range(5, 14))
    rms = np.sqrt(np.nanmean(np.concatenate([p for p in pats if p is not None])**2)) * 1e3
    def corr(lag):
        c = []
        for i in range(len(pats) - lag):
            p, q = pats[i], pats[i + lag]
            if p is None or q is None: continue
            ok = np.isfinite(p) & np.isfinite(q)
            if ok.sum() > 30: c.append(np.corrcoef(p[ok], q[ok])[0, 1])
        return np.mean(c) if c else np.nan
    Lz = np.nan
    for lag in range(1, len(pats) // 2):
        if corr(lag) < 0.5: Lz = lag * step; break
    else: Lz = (len(pats) // 2) * step
    return dict(rms3=rms, slope=slope, Lz=Lz, comb=comb, c4=corr(int(4/step)), c10=corr(int(10/step)), c20=corr(int(20/step)))

def model(name, z, a, R0):
    na, nz = len(a), len(z); F = np.zeros((na, nz)); pol = 1.0         # pol: tumble smoothing (mm at the wall)
    if name == 'LATHE':
        F += 0.005 * np.cos(2*(a[:, None] - 0.3)) + 0.003 * rng.standard_normal((na, nz))
        pol = 0.3
    elif name.startswith('MILL'):
        N = int(name.split('-')[1]); seg = 3 if 'SEG' in name else 1
        ed = np.array_split(np.arange(nz), seg)
        for idx in ed:
            st = np.arange(N) * 2*np.pi/N + np.radians(0.3) * rng.standard_normal(N); dep = 0.030 * rng.standard_normal(N)
            # radius of a flat facet at angle a for stop i: R0*cos(pi/N)/cos(a - st_i) -> use the deepest (min) facet cover
            d = ((a[:, None] - st[None, :] + np.pi) % (2*np.pi)) - np.pi
            facet = R0 * np.cos(np.pi/N) / np.cos(np.clip(d, -np.pi/2+1e-3, np.pi/2-1e-3)) - dep[None, :]
            facet[np.abs(d) > np.pi/2] = np.inf
            F[:, idx] = (facet.min(1) - R0)[:, None]
        pol = 2.0
    elif name.startswith('HAND'):
        Lz = float(name.split('-')[1])
        W = rng.standard_normal((na, nz)); Fk = np.fft.rfft(W, axis=0); kk = np.arange(Fk.shape[0]); kk[0] = 1
        W = np.fft.irfft(Fk * kk[:, None]**-1.1, n=na, axis=0); W = gaussian_filter1d(W, Lz/0.25, axis=1, mode='nearest')
        F += 0.1 * W / W.std()
    elif name == 'TEMPLATE':
        F += 0.05 * np.sin(z[None, :] / 7.0)                              # profile error, same at every angle
        W = gaussian_filter1d(gaussian_filter1d(rng.standard_normal((na, nz)), 2, axis=0, mode='wrap'), 8/0.25, axis=1)
        F += 0.02 * W / W.std()
    # tumble polish: smoothing along the wall in angle (pol mm) and height
    F = gaussian_filter1d(F, max(pol / (R0 * (a[1]-a[0])), 0.3), axis=0, mode='wrap'); F = gaussian_filter1d(F, pol/0.25, axis=1)
    return F + 0.002 * rng.standard_normal(F.shape)                       # scanner noise

if __name__ == '__main__':
    rows = []
    print(f"{'source':24s} rms3 um | slope | Lz mm | corr at 4/10/20 mm | comb N excess")
    for f in sorted(glob.glob(S + '*.json')):
        n = os.path.basename(f)[:-5]
        if n.startswith(('MASK', 'SYN')) or n.endswith(('B', 'F')) or 'UC1558' in n: continue
        z, a, P, E, s, D = damage(n); P = np.where(D['chips'] | D['bumps'], np.nan, P)
        m = metrics(z, a, P); rows.append((n, m))
        print(f"{n:24s} {m['rms3']:6.1f} | {m['slope']:+.2f} | {m['Lz']:5.1f} | {m['c4']:+.2f} {m['c10']:+.2f} {m['c20']:+.2f} | {m['comb']:.2f}")
    # models sampled on a real jar's grid (UC4356-hi-pub: handle gaps, 125 mm tall)
    z, a, P = load('UC4356-hi-pub'); R0 = np.nanmedian(P); gap = ~np.isfinite(P)
    print("\nmodels on UC4356-hi grid (3 random runs each)")
    for name in ['LATHE', 'TEMPLATE', 'MILL-12', 'MILL-24', 'MILL-48', 'MILLSEG-24', 'HAND-6', 'HAND-15']:
        for _ in range(3):
            F = model(name, z, a, R0); F[gap] = np.nan; m = metrics(z, a, F); rows.append((name, m))
            print(f"{name:24s} {m['rms3']:6.1f} | {m['slope']:+.2f} | {m['Lz']:5.1f} | {m['c4']:+.2f} {m['c10']:+.2f} {m['c20']:+.2f} | {m['comb']:.2f}")
    json.dump(rows, open(ANALYSIS + '/machine/fingerprint.json', 'w'), default=float)
