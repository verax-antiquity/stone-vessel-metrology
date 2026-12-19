import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, numpy as np, io, contextlib, sys
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()): import oor_sym as O
print("out-of-round radius (um) by distance from the nearest handle centre; rise toward the handle = root flare")
for n, v in O.out.items():
    if v['hline'] is None or n.startswith(('SYN','MASK')): continue
    a = np.degrees(np.array(O.D[n]['a'])) % 360; p = np.array(O.D[n]['pat'])*1e3
    d = np.minimum(abs(((a - v['hline'] + 180) % 360) - 180), abs(((a - v['hline'] - 180 + 180) % 360) - 180))
    bins = [(25,35),(35,45),(45,60),(60,90)]
    m = [p[(d>=lo)&(d<hi)].mean() if ((d>=lo)&(d<hi)).any() else np.nan for lo,hi in bins]
    print(f"{n:18s} " + '  '.join(f"{lo}-{hi}deg {x:+5.0f}" for (lo,hi),x in zip(bins,m)))
