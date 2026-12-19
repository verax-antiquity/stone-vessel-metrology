"""Rough (pitted) vs smooth areas. Texture = rms of the 1 mm high-pass outline along each meridian, in 3 mm
windows (3 meridians wide). Damage cells excluded. Rough = texture > 2x the scan's median texture.
Check: rough maps of two captures of one jar should correlate at the true angle (physical), not at wrong ones."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK, ANALYSIS
import numpy as np, sys, glob, os, io, contextlib
sys.path.insert(0, ANALYSIS + '/damage'); sys.path.insert(0, ANALYSIS + '/oor')
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()):
    from damage import damage, S
    from remainder_unbiased_pairs import dzfit
    from mirror import grid
from scipy.ndimage import gaussian_filter1d, uniform_filter
DZ = 0.25
def texture(n):
    z, a, P, E, s, D = damage(n); bad = D['chips'] | D['bumps'] | ~np.isfinite(P)
    Q = np.where(bad, 0, P); W = gaussian_filter1d((~bad).astype(float), 1/DZ, axis=1)
    hp = np.where(bad, np.nan, P - gaussian_filter1d(Q, 1/DZ, axis=1) / np.maximum(W, 1e-6))
    q = np.where(np.isfinite(hp), hp**2, 0); c = uniform_filter(np.isfinite(hp).astype(float), (3, int(3/DZ)), mode='wrap')
    T = np.sqrt(uniform_filter(q, (3, int(3/DZ)), mode='wrap') / np.maximum(c, 1e-6)); T[c < 0.5] = np.nan
    return z, a, T*1e3
if __name__ == '__main__':
    print(f"{'scan':22s} median texture um | 90th pct | rough area % (>2x median) | rough: lower/upper half | rough near rim top 15% / rest")
    for f in sorted(glob.glob(S + '*.json')):
        n = os.path.basename(f)[:-5]
        if n.startswith(('SYN', 'MASK')) or n.endswith(('B', 'F')) or 'UC15585' in n: continue
        z, a, T = texture(n); med = np.nanmedian(T); r = T > 2*med; ok = np.isfinite(T)
        zz = np.broadcast_to((z - z.min()) / (z.max() - z.min()), T.shape)
        f_ = lambda m: 100*np.sum(r & m & ok) / max(np.sum(m & ok), 1)
        print(f"{n:22s} {med:6.1f}           | {np.nanpercentile(T, 90):5.1f}    | {100*r[ok].mean():5.1f}                     | "
              f"{f_(zz < .5):5.1f} / {f_(zz >= .5):5.1f}          | {f_(zz > .85):5.1f} / {f_(zz <= .85):5.1f}")
    print("\nrepeat check (correlation of texture maps between captures)")
    for A, B, rot in [('UC14996-hi-pub', 'UC14996-lo-pub', 0), ('UC15603-hi-pub', 'UC15603-lo-pub', 0), ('UC15604-hi-pub', 'UC15604-lo-pub', 0),
                      ('UC15606-hi-pub', 'UC15606-lo-pub', 0), ('UC5408A-hi-pub', 'UC5408A-lo-pub', 0), ('UC4354-hi-pub', 'UC4354-lo-pub', 0),
                      ('UC15626-hi-pub', 'UC15626-lo-pubF', 186), ('UC15607-hi-30deg-pub', 'UC15607-lo-30deg-pub', 180),
                      ('UC4356-hi-pub', 'UC4356-lo-30deg-pub', 180), ('Vase-5', 'vase-5-WM', 0)]:
        dz = dzfit(A, B); za, aa, Ta = texture(A); zb, ab, Tb = texture(B); zb = zb + dz
        g = np.arange(max(za.min(), zb.min()), min(za.max(), zb.max()), 0.25)
        X = np.log(np.array([np.interp(g, za, r, left=np.nan, right=np.nan) for r in grid(aa, Ta)]))
        def mt(o):
            Y = np.log(np.array([np.interp(g, zb, r, left=np.nan, right=np.nan) for r in grid(ab + np.radians(o), Tb)])); ok = np.isfinite(X) & np.isfinite(Y)
            x, y = X[ok]-X[ok].mean(), Y[ok]-Y[ok].mean(); return x@y/np.sqrt((x@x)*(y@y))
        w = np.array([mt(rot + o) for o in list(range(30, 151, 6)) + list(range(210, 331, 6))])
        print(f"  {A[:8]:9s} true {mt(rot):+.2f} | wrong {w.mean():+.2f} sd {w.std():.2f} | z {(mt(rot)-w.mean())/w.std():+.1f}")
