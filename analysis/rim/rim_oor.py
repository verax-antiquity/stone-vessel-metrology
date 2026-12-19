"""Rim-style roundness from the 120-meridian outlines (handle zones excluded, axis refined).
Per slice: least-squares circle (R + cx cos + cy sin), report rms and peak |deviation|.
Ends = top and bottom 3 mm of the measured body range; whole = all slices."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, glob, os, numpy as np
rows = []
for f in sorted(glob.glob(WORK + '/oor/*.json')):
    n = os.path.basename(f)[:-5]
    if n.startswith(('SYN', 'MASK')): continue
    d = json.load(open(f)); z = np.array(d['z']); P = np.array(d['P']); a = np.array(d['ang'])
    B = np.c_[np.ones_like(a), np.cos(a), np.sin(a)]
    E = P - B @ np.linalg.lstsq(B, P, rcond=None)[0]          # residual per meridian x slice
    rms = np.sqrt((E ** 2).mean(0)) * 1e3; pk = np.abs(E).max(0) * 1e3
    def band(sel): return np.median(rms[sel]), np.median(pk[sel])
    top = z >= z.max() - 3; bot = z <= z.min() + 3
    rows.append((n, len(a), *band(top), *band(bot), *band(np.ones_like(z, bool)), np.min(pk)))
print(f"{'jar':18s} mer | top3mm rms peak | bot3mm rms peak | whole rms peak | best single slice peak")
for r in rows:
    print(f"{r[0]:18s} {r[1]:3d} | {r[2]:5.0f} {r[3]:5.0f} | {r[4]:5.0f} {r[5]:5.0f} | {r[6]:5.0f} {r[7]:5.0f} | {r[8]:5.0f}")
