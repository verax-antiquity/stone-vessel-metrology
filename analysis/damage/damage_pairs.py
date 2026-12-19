"""Do the damage maps of two captures of one jar land on the same place? Overlap at the true alignment
vs at wrong rotations (same z registration)."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK, ANALYSIS
import numpy as np, sys
sys.path.insert(0, ANALYSIS + '/damage'); sys.path.insert(0, ANALYSIS + '/oor')
sys.path.insert(0, WORK)
from damage import damage
from remainder_unbiased_pairs import dzfit
from mirror import grid
from scipy.ndimage import binary_dilation
pairs = [('UC14996-hi-pub', 'UC14996-lo-pub', 0), ('UC15603-hi-pub', 'UC15603-lo-pub', 0), ('UC15604-hi-pub', 'UC15604-lo-pub', 0),
         ('UC15606-hi-pub', 'UC15606-lo-pub', 0), ('UC5408A-hi-pub', 'UC5408A-lo-pub', 0), ('UC15626-hi-pub', 'UC15626-lo-pubF', 186),
         ('UC15607-hi-30deg-pub', 'UC15607-lo-30deg-pub', 180), ('UC4356-hi-pub', 'UC4356-lo-30deg-pub', 180), ('Vase-5', 'vase-5-WM', 0)]
print("pair | chip cells A, B | share of A's chips that B also has: true angle | wrong angles mean (max)")
for A, B, rot in pairs:
    dz = dzfit(A, B); za, aa, _, _, _, Da = damage(A); zb, ab, _, _, _, Db = damage(B); zb = zb + dz
    g = np.arange(max(za.min(), zb.min()), min(za.max(), zb.max()), 0.25)
    X = np.array([np.interp(g, za, r) for r in grid(aa, Da['chips'].astype(float))]) > 0.5
    def ov(o):
        Y = np.array([np.interp(g, zb, r) for r in grid(ab + np.radians(o), Db['chips'].astype(float))]) > 0.5
        Y = binary_dilation(Y, iterations=2)
        return (X & Y).sum() / max(X.sum(), 1)
    w = [ov(rot + o) for o in range(30, 331, 10) if abs(o - 180) > 20]
    print(f"{A[:8]:9s} | {X.sum():5d} {Db['chips'].sum():5d} | {ov(rot):.2f} | {np.mean(w):.2f} ({np.max(w):.2f})")
