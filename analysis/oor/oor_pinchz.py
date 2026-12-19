import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import numpy as np, io, contextlib, sys
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()): import oor_sym as O
from oor_an import resid
from scipy.ndimage import gaussian_filter1d
jars = ['UC4978-lo','UC6192-lo','UC6226-lo','UC15607-lo-30deg','UC15626-lo-30deg','UC15655-lo','UC4354-lo','UC4356-hi','UC5408A-lo',
        'UC14996-hi-pub','UC15603-hi-pub','UC15604-hi-pub','UC15629-hi','UC15606-hi-pub','Vase-5']
print("pinch = radius 25-45 deg from handles minus radius 60-90 deg (um); negative = pinched. 8 height bands, bottom -> top of measured body")
for n in jars:
    z, a, R = resid(n); h = O.out[n]['hline']
    d = np.degrees(a) % 360; d = np.minimum(abs(((d - h + 180) % 360) - 180), abs(((d - h) % 360) - 180))
    near = (d >= 25) & (d < 45); far = (d >= 60) & (d <= 90)
    pz = (R[near].mean(0) - R[far].mean(0)) * 1e3
    b = np.array_split(np.arange(len(z)), 8)
    print(f"{n:18s} z {z.min():5.1f}-{z.max():5.1f} mm | " + ' '.join(f"{pz[i].mean():+5.0f}" for i in b))
