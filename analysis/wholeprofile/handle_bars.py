"""Radius bars for the handle: the part of the outline through a handle that leaves the body outline is split
into arcs (best circle per piece, optimal split), as for the body (settings_fit.py)."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, numpy as np, sys
from scipy.spatial import cKDTree
name = sys.argv[1]; A = json.load(open(f'{_A}/wholeprofile/analyse_{name}.json'))
ref = np.asarray(A['ref']); H = np.asarray(A['handle'])
t = cKDTree(np.vstack([np.linspace(ref[i], ref[i+1], 11)[:-1] for i in range(len(ref)-1)]))
d, i = t.query(H); H = H + np.median((t.data[i] - H)[d < 0.5], 0)      # same frame as the body outline
d, _ = t.query(H); out = np.where(d > 0.03)[0]
# the longest run of points off the body outline = the handle
runs = np.split(out, np.where(np.diff(out) > 3)[0] + 1); run = max(runs, key=len)
a, b = max(run[0] - 2, 0), min(run[-1] + 3, len(H)); Q = H[a:b]
def circ(P):
    M = np.c_[2 * P, np.ones(len(P))]; c = np.linalg.lstsq(M, (P**2).sum(1), rcond=None)[0]
    R = np.sqrt(max(c[2] + c[0]**2 + c[1]**2, 1e-9)); return c[:2], R, np.hypot(*(P - c[:2]).T) - R
n = len(Q); C = np.full((n + 1, n + 1), np.inf)
for i0 in range(n):
    for j in range(i0 + 3, n + 1): C[i0, j] = np.sum(circ(Q[i0:j])[2]**2)
def seg(K):
    D = np.full((K + 1, n + 1), np.inf); D[0, 0] = 0; B = np.zeros((K + 1, n + 1), int)
    for q in range(1, K + 1):
        for j in range(3 * q, n + 1):
            v = D[q - 1, :j] + C[:j, j]; k = int(np.argmin(v)); D[q, j], B[q, j] = v[k], k
    cuts = [n]
    for q in range(K, 0, -1): cuts.append(B[q, cuts[-1]])
    return cuts[::-1]
print(f"{name}: handle leaves the body outline between z {Q[0,1]:.1f} and {Q[-1,1]:.1f} mm, stands out {d.max():.1f} mm, outline {np.sum(np.hypot(*np.diff(Q,axis=0).T)):.1f} mm long")
for K in range(2, 9):
    cuts = seg(K); dd = np.concatenate([circ(Q[x:y])[2] for x, y in zip(cuts[:-1], cuts[1:])]) * 1e3
    rms = np.sqrt(np.mean(dd**2)); print(f"  {K} arcs: rms {rms:5.1f} um, worst {np.abs(dd).max():5.0f} um", flush=True)
    if rms < 15: break
arcs = []
for x, y in zip(cuts[:-1], cuts[1:]):
    c, R, _ = circ(Q[x:y]); P = Q[x:y]; tt = np.unwrap(np.arctan2(P[:, 1] - c[1], P[:, 0] - c[0]))
    s = np.linspace(tt[0], tt[-1], 30); arcs.append(dict(R=float(R), c=c.tolist(), pts=np.c_[c[0] + R*np.cos(s), c[1] + R*np.sin(s)].round(3).tolist()))
    print(f"     bar {R:7.2f}  pivot ({c[0]:7.2f}, {c[1]:7.2f})  z {P[0,1]:6.1f} to {P[-1,1]:6.1f}")
json.dump(dict(z_from=float(Q[0, 1]), z_to=float(Q[-1, 1]), arcs=arcs, outline=Q.round(3).tolist()),
          open(f'{_A}/wholeprofile/handle_bars_{name}.json', 'w'))
