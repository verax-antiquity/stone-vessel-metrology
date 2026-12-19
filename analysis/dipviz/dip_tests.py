"""Handle-dip tests on the out-of-round grids (handle zones are gaps in the angle list; handle = gap centre).
dip(z) = mean radius 25-55 deg from the handles minus mean radius 70-110 deg from them.
 - shape: how many mm of height the dip is deeper than half its maximum (one band = short; follows body = long),
          and correlation of dip with the slice's mean radius (follows the body's width).
 - texture: rms of the 5 mm-scale roughness (radius minus a 5 mm running mean, up the height) in the dip zone vs
            the reference zone. Rubbed areas should be smoother (ratio < 1)."""
import json, sys, numpy as np
from scipy.ndimage import uniform_filter1d
S = sys.argv[1]
def load(n):
    d = json.load(open(f'{S}/oor/{n}.json')); a = np.degrees(np.array(d['ang'])); P = np.array(d['P'], float); z = np.array(d['z'])
    if P.shape[0] != len(a): P = P.T
    g = np.diff(np.r_[a, a[0] + 360]); hs = [(a[i] + g[i]/2) % 360 for i in np.where(g > 30)[0]]
    return a, P, z, hs
def dist(a, h): return np.abs((a - h + 180) % 360 - 180)
if __name__ == '__main__':
    print("jar                    dz mm | dip deepest um at z | band width (mm deeper than half) / body height | corr w width | rough dip/ref um ratio")
    for n in sys.argv[2:]:
        a, P, z, hs = load(n); dz = z[1] - z[0]
        dmin = np.min([dist(a, h) for h in hs], 0)
        dzone = (dmin > 25) & (dmin < 55); rzone = (dmin > 70) & (dmin < 110)
        dip = P[dzone].mean(0) - P[rzone].mean(0); dip -= np.median(dip[:3]) * 0  # raw
        k = int(np.argmin(dip)); band = np.sum(dip < dip[k] / 2) * dz
        c = np.corrcoef(dip, P.mean(0))[0, 1]
        w = max(3, int(round(5 / dz)))
        Rr = P - uniform_filter1d(P, w, axis=1, mode='nearest')
        rd, rr = Rr[dzone].std() * 1e3, Rr[rzone].std() * 1e3
        print(f"{n:22s} {dz:5.2f} | {dip[k]*1e3:7.0f} at {z[k]:5.1f} | {band:5.0f} / {z[-1]-z[0]:4.0f}  | {c:+.2f} | {rd:4.0f}/{rr:4.0f} = {rd/rr:.2f}")
