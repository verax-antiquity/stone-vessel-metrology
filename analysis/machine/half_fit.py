"""Half-jar cross-check of the vertical-pass fit. Each two-handled jar is cut into two halves
(each half = the 180 deg around one handle). The pass geometry is fitted on half A only, then that same
geometry is scored on half B, against (i) the best possible fit on B, (ii) LATHE and HAND fakes on B.
If the model only 'explains' a jar because it was tuned to it, the transferred fit should score no
better than HAND on the unseen half."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import ANALYSIS
import sys, json, numpy as np
sys.path.insert(0, ANALYSIS + '/machine')
from flankpass import load, measure, sd, S, build
from flankpass_fit import field, score
rng = np.random.default_rng(7)
grid = [(w, c, asym, full) for w in (30, 45, 60, 75, 90, 110) for c in (0, 20, 40, 60)
        for asym in ((1.0,) if c == 0 else (1.0, 1.5, 2.5, 4.0)) for full in (0, 1)]

def half(P, a, h): Q = P.copy(); Q[np.abs(sd(a, h)) > 90] = np.nan; return Q

def fitscore(a, z, h, R, zh, Pm, r, prm):
    w, c, asym, full = prm
    F = field(a, z, [h], R, zh, w, c, asym, full); Q0 = R[None, :] + F; Q0[~np.isfinite(Pm)] = np.nan
    k = r['oval_um'] / max(measure(a, Q0, z, [h], zh)['oval_um'], 1e-6)
    Q = R[None, :] + F * k + rng.normal(0, 0.010, F.shape); Q[~np.isfinite(Pm)] = np.nan
    return score(r, measure(a, Q, z, [h], zh))

for n in ['UC5408A-lo', 'UC15607-lo-30deg', 'UC4356-hi', 'UC6226-lo']:
    a, P, z, hs = load(n); zh = json.load(open(f'{S}/feat/{n}.json'))['handle_z'] - 4; R = np.nanmean(P, 0)
    if len(hs) < 2: print(n, 'needs 2 handles'); continue
    for A, B in ((hs[0], hs[1]), (hs[1], hs[0])):
        PA, PB = half(P, a, A), half(P, a, B)
        rA, rB = measure(a, PA, z, [A], zh), measure(a, PB, z, [B], zh)
        sA = [(fitscore(a, z, A, R, zh, PA, rA, p), p) for p in grid]; best = min(sA)[1]
        sB = [fitscore(a, z, B, R, zh, PB, rB, p) for p in grid]
        trans = fitscore(a, z, B, R, zh, PB, rB, best)
        hand = []
        for _ in range(20):
            Q = R[None, :] + build('HAND', a, z, [B], R, zh) + rng.normal(0, 0.010, P.shape); Q[~np.isfinite(PB)] = np.nan
            hand.append(score(rB, measure(a, Q, z, [B], zh)))
        Q = R[None, :] + rng.normal(0, 0.010, P.shape); Q[~np.isfinite(PB)] = np.nan
        lat = score(rB, measure(a, Q, z, [B], zh))
        rank = int(np.sum(np.array(sB) < trans))
        print(f"{n:17s} fit on handle {A:3.0f} -> test on {B:3.0f}: params w{best[0]} c{best[1]} asym{best[2]} {'full' if best[3] else 'stop'} | "
              f"score on unseen half {trans:6.1f} (rank {rank}/{len(grid)}; best {min(sB):5.1f}) | HAND median {np.median(hand):6.1f} | LATHE {lat:7.1f}")
