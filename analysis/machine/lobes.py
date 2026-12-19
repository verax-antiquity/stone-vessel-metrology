"""Lobe search: is there a preferred number of lobes/facets per turn (k = 3..40)?
Data: oor grids (meridians every 3 deg, handle zones +-25 deg already out), damage (chips + bumps) masked.
Slices every 2 mm in height (independent-ish). Per slice: least-squares fit of circle + cos/sin(k theta) for each k.
Two measures per k:
  amp   = median amplitude over slices (um)
  coh   = |mean over slices of exp(i k phase)|: does the lobe pattern stay at the same angle up the jar?
          A vertically milled, indexed jar would give coherent facets (coh near 1) at k = number of index stops.
Null: same jar, slices rotated by random angles before averaging (keeps amplitudes, destroys alignment) ->
      coh_null 99th percentile per k. Also amp compared with the median of neighbouring k (+-3) to find peaks."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK, ANALYSIS
import numpy as np, sys, glob, os, json, io, contextlib
sys.path.insert(0, ANALYSIS + '/damage'); sys.path.insert(0, ANALYSIS + '/oor')
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()):
    from damage import damage, S
K = np.arange(3, 41); rng = np.random.default_rng(0)
def spectrum(n):
    z, a, P, E, s, D = damage(n); bad = D['chips'] | D['bumps']
    Q = np.where(bad, np.nan, P); step = int(2 / 0.25); amp = []; ph = []
    for j in range(0, Q.shape[1], step):
        y = Q[:, j]; ok = np.isfinite(y)
        if ok.sum() < 60: continue
        aa, yy = a[ok], y[ok]; A0 = np.c_[np.ones_like(aa), np.cos(aa), np.sin(aa)]
        yy = yy - A0 @ np.linalg.lstsq(A0, yy, rcond=None)[0]
        am, p = [], []
        for k in K:
            M = np.c_[np.ones_like(aa), np.cos(aa), np.sin(aa), np.cos(k*aa), np.sin(k*aa)]
            c = np.linalg.lstsq(M, yy, rcond=None)[0]; am.append(np.hypot(c[3], c[4])); p.append(np.arctan2(c[4], c[3]))
        amp.append(am); ph.append(p)
    return np.array(amp) * 1e3, np.array(ph)
if __name__ == '__main__':
    out = {}; hits = []
    print("scan | slices | strongest coherent k: coh (null99) amp um | k with amp peak > 2x neighbours")
    for f in sorted(glob.glob(S + '*.json')):
        n = os.path.basename(f)[:-5]
        if n.startswith(('MASK',)) or n.endswith(('B', 'F')) or 'UC15585' in n or 'UC15581' in n: continue
        try: A, Ph = spectrum(n)
        except Exception as e: print(n, 'fail', e); continue
        if len(A) < 5: continue
        w = A / A.sum(0)                                    # weight slices by lobe strength
        coh = np.abs((w * np.exp(1j * Ph)).sum(0))
        nul = []
        for _ in range(300):
            rot = rng.uniform(0, 2*np.pi, (len(A), 1)) * K[None, :]
            nul.append(np.abs((w * np.exp(1j * (Ph + rot))).sum(0)))
        n99 = np.percentile(nul, 99, 0); med = np.median(A, 0)
        sig = coh > n99
        peaks = [int(k) for i, k in enumerate(K) if med[i] > 2 * np.median(med[max(0, i-3):i+4][np.arange(len(med[max(0, i-3):i+4])) != min(i, 3)])]
        best = int(np.argmax(coh - n99))
        out[n] = dict(K=K.tolist(), amp=med.tolist(), coh=coh.tolist(), null99=n99.tolist(), slices=len(A))
        print(f"{n:22s} | {len(A):3d} | k={K[best]:2d}: {coh[best]:.2f} ({n99[best]:.2f}) {med[best]:5.1f} | sig k: {[int(k) for k in K[sig]]} | amp peaks {peaks}")
    json.dump(out, open(ANALYSIS + '/machine/lobes.json', 'w'))
