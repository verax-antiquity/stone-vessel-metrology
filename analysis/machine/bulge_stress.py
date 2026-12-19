"""Stress test of sign V3 (oval follows the bulge, zero near the waist).
Fakes on each real grid:
  VERT-weak  flank passes like VERT but only 0.15-0.5 mm deep (closer to the smaller Petrie ovals)
  HAND-big   random abrasion scaled x3 (bigger random ovals)
  BULGE-ACC  a lathe-turned jar held slightly oval in the chuck: oval proportional to R (no zero at the waist)
Each with: scanner bow 20-70 um, scanner oval, noise, then extra missing data (10/25/40% of slices dropped
and random 30-deg angle gaps). Report % scoring V3 = 1. Wanted: VERT stays high, others stay low."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import ANALYSIS
import sys, json, numpy as np
sys.path.insert(0, ANALYSIS + '/machine')
import fake_jars as FJ
from flankpass import load, S, build
from flankpass_fit import field
rng = np.random.default_rng(21); FJ.rng = rng
def drop(Q, a, frac):
    Q = Q.copy(); nz = Q.shape[1]
    Q[:, rng.random(nz) < frac] = np.nan
    for _ in range(int(frac * 6)):
        c = rng.uniform(0, 360); Q[np.abs((a - c + 180) % 360 - 180) < 15] = np.nan
    return Q
print(f"{'jar':18s} {'kind':10s}  % V3=1 at missing 0%  10%  25%  40%")
for n in ['UC5408A-lo', 'UC15607-lo-30deg', 'UC4356-hi', 'UC6226-lo', 'UC14996-lo-pub']:
    a, P, z, hs = load(n); R = np.nanmean(P, 0)
    try: zh = json.load(open(f'{S}/feat/{n}.json'))['handle_z'] - 4
    except Exception: zh = z.max()
    for kind in ('VERT', 'VERT-weak', 'HAND', 'HAND-big', 'BULGE-ACC'):
        row = []
        for frac in (0, .1, .25, .4):
            v = []
            for rep in range(30):
                F = FJ.scanner(a, z)
                if kind.startswith('VERT'):
                    F += field(a, z, hs, R, zh, 90, 20, rng.uniform(1.5, 4), 1) * (rng.uniform(0.8, 1.6) if kind == 'VERT' else rng.uniform(0.15, 0.5))
                elif kind == 'HAND': F += build('HAND', a, z, hs, R, zh)
                elif kind == 'HAND-big': F += 3 * build('HAND', a, z, hs, R, zh)
                else: F += rng.uniform(0.003, 0.008) * R[None, :] * np.cos(2 * (np.radians(a)[:, None] - rng.uniform(0, np.pi)))
                Q = R[None, :] + F; Q[~np.isfinite(P)] = np.nan; Q = drop(Q, a, frac)
                try: v.append(FJ.signs(a, Q, hs)[0][2])
                except Exception: pass
            row.append(np.mean(v) * 100 if v else np.nan)
        print(f"{n:18s} {kind:10s}  {'':16s}" + ' '.join(f"{x:4.0f}" for x in row))
