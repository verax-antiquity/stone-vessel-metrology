import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, glob, os, numpy as np
from scipy.signal import lombscargle
S = WORK + '/oor/'
def resid(n):
    d = json.load(open(S + n + '.json')); z = np.array(d['z']); a = np.array(d['ang'])
    P = np.array([[np.nan if v is None else v for v in row] for row in d['P']])
    if P.shape[0] != len(a): P = P.T                    # n_ang x nz
    keep = np.isfinite(P).mean(1) > 0.9; a, P = a[keep], P[keep]
    o = np.argsort(a); a, P = a[o], P[o]
    for i in range(len(a)):                             # fill small holes along height
        f = np.isfinite(P[i]); P[i] = np.interp(z, z[f], P[i, f])
    M = np.c_[np.ones_like(a), np.cos(a), np.sin(a)]
    R = P - M @ np.linalg.lstsq(M, P, rcond=None)[0]   # out-of-round residual per slice
    return z, a, R
def analyse(z, a, R):
    U, s, Vt = np.linalg.svd(R, full_matrices=False)
    share = s[0]**2 / (s**2).sum()
    pat = U[:, 0] * s[0] * np.sign(Vt[0].mean()) / np.sqrt(len(z))   # angular pattern, mm (typical)
    w = 2*np.pi / np.radians(np.arange(8, 181, 1.0))                  # periods 8..180 deg
    pg = lombscargle(a, pat - pat.mean(), w, normalize=True)
    per = np.degrees(2*np.pi / w[np.argmax(pg)])
    # how the pattern's strength changes with height
    prof = Vt[0] * s[0] / np.sqrt(len(a))
    return dict(rms=np.sqrt(np.mean(R**2))*1e3, share=share, pat=pat, per=per, pgmax=pg.max(), prof=prof)
if __name__ == '__main__':
    out = {}
    print(f"{'jar':22s} cover  oor_rms um | vertical-pattern share | pattern rms um | best period deg (power)")
    for f in sorted(glob.glob(S + '*.json')):
        n = os.path.basename(f)[:-5]
        z, a, R = resid(n); r = analyse(z, a, R)
        out[n] = dict(z=z.tolist(), a=a.tolist(), **{k: (v.tolist() if hasattr(v, 'tolist') else v) for k, v in r.items()})
        print(f"{n:22s} {len(a)*3:4d}deg {r['rms']:6.0f} | {r['share']:.2f} | {np.sqrt(np.mean(np.array(r['pat'])**2))*1e3:5.0f} | {r['per']:5.0f} ({r['pgmax']:.2f})")
    json.dump(out, open(WORK + '/oor_an.json', 'w'))
