"""Dip on each flank of each handle, up the height. Flank + = increasing angle side, - = decreasing.
Value = mean radius 25-55 deg on that flank minus mean radius 70-110 deg from the handles (um), in 5 height bands."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import ANALYSIS
import sys, numpy as np
sys.path.insert(0, ANALYSIS + '/dipviz'); from dip_tests import load, dist
S = sys.argv[1]
for n in sys.argv[2:]:
    a, P, z, hs = load(n); dmin = np.min([dist(a, h) for h in hs], 0)
    ref = P[(dmin > 70) & (dmin < 110)].mean(0)
    b = np.array_split(np.arange(len(z)), 6)
    print(f"{n}  handles at {[round(h) for h in hs]} deg; height bands (mm): " + ' '.join(f"{z[i[0]]:.0f}-{z[i[-1]]:.0f}" for i in b))
    for h in hs:
        s = (a - h + 180) % 360 - 180
        for side, m in (('+', (s > 25) & (s < 55)), ('-', (s < -25) & (s > -55))):
            if m.sum() < 3: continue
            d = (P[m].mean(0) - ref) * 1e3
            print(f"   handle {h:5.0f} flank {side}: " + ' '.join(f"{d[i].mean():6.0f}" for i in b))
