"""Fake-jar test of the lathe-vs-vertical signs V1-V4 (lathe_vs_vertical.py scoring).
For each real handled jar grid (same angles, heights, handle gaps, mean profile) we build 40 fakes of each kind:
  LATHE  round + scanner-like errors only: oval 3-26 um in a random, slowly drifting direction,
         a 20-70 um random bow in the centre (the scanner bend), 10 um noise
  HAND   LATHE errors + random abrasion (flankpass HAND model), oval in a random direction
  VERT   LATHE errors + full-height flank passes beside the handles (best-fit geometry: half-width 90,
         offset 20, asym 1.5-4, depth 0.8-1.6 mm)
If LATHE or HAND fakes score as 'vertical', the signs are biased."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import ANALYSIS
import sys, json, numpy as np
from scipy.ndimage import gaussian_filter1d
sys.path.insert(0, ANALYSIS + '/machine')
from flankpass import load, sd, S, build
from flankpass_fit import field
rng = np.random.default_rng(11)

def signs(a, P, hs):
    ar = np.radians(a); ov = []; ang = []; R = []
    for j in range(P.shape[1]):
        y = P[:, j]; k = np.isfinite(y)
        if k.sum() < 20: continue
        A = np.c_[np.ones(k.sum()), np.cos(ar[k]), np.sin(ar[k]), np.cos(2*ar[k]), np.sin(2*ar[k])]
        c, *_ = np.linalg.lstsq(A, y[k], rcond=None)
        ov.append(np.hypot(c[3], c[4]) * 1e3); ang.append(np.arctan2(c[4], c[3]) / 2); R.append(c[0])
    ov, ang, R = map(np.array, (ov, ang, R)); om = np.median(ov); V = [int(om > 40), 0, 0, 0]
    if om > 40:
        m = np.degrees(np.angle(np.mean(np.exp(2j * ang))) / 2); d = abs(((m - hs[0]) + 90) % 180 - 90)
        V[1] = int(d < 25 or d > 65)
        al, b = np.polyfit(R, ov, 1); r = np.corrcoef(R, ov)[0, 1]; R0 = -b / al if al else np.nan
        V[2] = int(r > 0.6 and abs(R0 - R.min()) < 0.25 * (R.max() - R.min()))
        dmin = np.min([np.abs(sd(a, h)) for h in hs], 0)
        fl = np.nanmean(P[(dmin > 25) & (dmin < 55)], 0) - np.nanmean(P[(dmin > 70) & (dmin < 110)], 0)
        V[3] = int(np.nanmean(fl) * 1e3 < -40)
    return V, om

def scanner(a, z):
    ar = np.radians(a)[:, None]; nz = len(z)
    amp = rng.uniform(0.003, 0.026); ph = rng.uniform(0, np.pi) + np.cumsum(rng.normal(0, 0.02, nz))
    F = amp * np.cos(2 * (ar - ph[None, :]))
    zz = (z - z.mean()) / (np.ptp(z) / 2); bow = rng.uniform(0.02, 0.07) * (1 - zz ** 2); d = rng.uniform(0, 2*np.pi)
    F += bow[None, :] * np.cos(ar - d)
    return F + rng.normal(0, 0.010, F.shape)

if __name__ == "__main__":
    jars = ['UC5408A-lo', 'UC15607-lo-30deg', 'UC4356-hi', 'UC6226-lo', 'UC14996-lo-pub', 'UC4978']
    print(f"{'jar':18s} {'kind':5s}  % of fakes scoring 1 on  V1   V2   V3   V4 | mean signs /4 | real")
    out = {}
    for n in jars:
        try: a, P, z, hs = load(n)
        except Exception as e: print(n, 'missing', e); continue
        if len(hs) < 1: print(n, 'no handles'); continue
        R = np.nanmean(P, 0); real, _ = signs(a, P, hs)
        try: zh = json.load(open(f'{S}/feat/{n}.json'))['handle_z'] - 4
        except Exception: zh = z.max()
        for kind in ('LATHE', 'HAND', 'VERT'):
            Vs = []
            for rep in range(40):
                F = scanner(a, z)
                if kind == 'HAND': F += build('HAND', a, z, hs, R, zh)
                if kind == 'VERT':
                    G = field(a, z, hs, R, zh, 90, 20, rng.uniform(1.5, 4), 1)
                    F += G * rng.uniform(0.8, 1.6)
                Q = R[None, :] + F; Q[~np.isfinite(P)] = np.nan
                Vs.append(signs(a, Q, hs)[0])
            Vs = np.array(Vs); out[f'{n} {kind}'] = Vs.mean(0).tolist()
            print(f"{n:18s} {kind:5s}  {'':24s}" + ' '.join(f"{x*100:4.0f}" for x in Vs.mean(0)) + f" | {Vs.sum(1).mean():4.1f}" + (f"          | {sum(real)}/4 {real}" if kind == 'LATHE' else ''))
    json.dump(out, open(ANALYSIS + '/machine/fake_jars.json', 'w'), indent=1)
