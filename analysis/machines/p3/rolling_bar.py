"""P3b: replace band + hook-ups by one rigid bar captured between pegs ('rolling bar').
A G1 arc chain is exactly the path of a point on a rigid bar that pivots on peg 1, then peg 2, ... : at every join
the two centres and the tool are on one line (the shared normal), so the bar can hand over from peg to peg.
Same-side joins: the contact moves along the bar by |R_i - R_i+1|; side switches: the new peg is beyond the tool.
This script checks (1) that a tool fixed on the bar reproduces the chain, (2) which face of the bar each peg
must touch, (3) whether any other peg ever crosses the bar (collision), for bar half-thickness 0.5 mm.
Writes rolling_bar_Vase.json / .txt."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, numpy as np
H = _A + '/machines/p3/'
r = json.load(open(H + 'wrap_fit_Vase.json'))['18_free']
J = np.array(r['joints']); R = np.array(r['R']); L = np.array(r['L']); K = 1 / R; N = len(R)
C = J[:-1, :2] + R[:, None] * np.c_[-np.sin(J[:-1, 2]), np.cos(J[:-1, 2])]
# bar frame: unit vector e from tool toward the active peg's side is not fixed; use the curve normal n(theta)
# bar direction b(t) = n(theta(t)) = (-sin th, cos th); peg i sits at bar coordinate u_i = R_i (signed)
u = R.copy()
lines = ['P3b rolling bar for PV001 (18-arc G1 chain).', 'peg  R(mm)  bar coordinate u (mm from tool)  face']
face = []
for i in range(N):
    # which face: the bar rotates about peg i with omega = k * ds/dt; the peg must be on the side the bar presses
    # toward. Load (weight/hand) pushes bar onto peg: face = sign of curvature (+: bar's 'left' face, -: right face)
    face.append('A' if K[i] > 0 else 'B')
    lines.append(f'{i+1:3d} {R[i]:8.2f}  {u[i]:8.2f}  {face[-1]}')
umin, umax = min(u.min(), 0) - 3, max(u.max(), 0) + 3
lines.append(f'bar must run from u={umin:.1f} to u={umax:.1f} mm (length {umax-umin:.0f} mm), tool at u=0')
# simulate and check collisions
hit = []; maxdev = 0
for i in range(N):
    x0, z0, t0 = J[i]; prev = {}
    for sv in np.linspace(0, L[i], 400)[1:-1]:                 # interior only: hand-over moments are allowed contacts
        th = t0 + K[i] * sv
        tool = np.array([x0 + (np.sin(th) - np.sin(t0)) / K[i], z0 - (np.cos(th) - np.cos(t0)) / K[i]])
        b = np.array([-np.sin(th), np.cos(th)])
        maxdev = max(maxdev, np.linalg.norm(tool + u[i] * b - C[i]))
        for j in range(N):
            if j == i: continue
            d = C[j] - tool; along = d @ b; perp = d @ np.array([b[1], -b[0]])
            inside = umin < along < umax
            crossed = j in prev and prev[j][0] and np.sign(perp) != np.sign(prev[j][1])
            if inside and crossed:
                near_end = sv < 0.03 * L[i] or sv > 0.97 * L[i]
                if not (abs(j - i) == 1 and near_end): hit.append((i + 1, j + 1, round(float(along), 2), round(float(perp), 3)))
            prev[j] = (inside, perp)
lines.append(f'consistency: active peg stays on the bar to within {maxdev*1000:.2f} um')
uniq = sorted(set((a, b) for a, b, _, _ in hit))
lines.append(f'collisions (another peg crosses the bar line while it is in use): {len(uniq)} pairs')
for a, b in uniq: lines.append(f'  while pivoting on peg {a}, peg {b} touches the bar')
open(H + 'rolling_bar_Vase.txt', 'w').write('\n'.join(lines) + '\n')
json.dump(dict(C=C.tolist(), u=u.tolist(), face=face, umin=umin, umax=umax, collisions=uniq), open(H + 'rolling_bar_Vase.json', 'w'))
print('\n'.join(lines))

# ---- seats instead of a full bar: peg j only ever touches the bar at u_j, so the 'bar' can be a spine with one small
# seat (pad) per peg. A crossing peg only collides if it passes through a seat (|along - u_m| < 2 mm).
# Pegs are made in depth layers: a peg of layer d reaches depths 0..d from the board; seat m sits at depth layer_m
# with a stem forward to the spine. A peg j crossing seat m collides unless layer_j < layer_m.
import itertools
need = set()
for (i, j, along, perp) in hit:
    for m in range(N):
        if m + 1 != j and abs(along - u[m]) < 2.0: need.add((j - 1, m))
# longest-path layering
layer = [0] * N
for _ in range(N + 2):
    ch = False
    for a, m in need:
        if layer[m] <= layer[a]: layer[m] = layer[a] + 1; ch = True
    if not ch: break
cyc = ch
L2 = [f'seat conflicts (peg must be shorter than seat depth): {sorted((a+1, m+1) for a, m in need)}',
      'a consistent layering exists' if not cyc else 'NO consistent layering (cycle)',
      f'depth layers needed: {max(layer)+1}; layer per peg: ' + ', '.join(f'{k+1}:{layer[k]}' for k in range(N))]
print('\n'.join(L2)); open(H + 'rolling_bar_Vase.txt', 'a').write('\n'.join(L2) + '\n')

# ---- open seats: can each seat be a one-sided hook? Seat j arrives at its peg moving (perpendicular to the bar)
# with sign v_in = sign((u_j - u_j-1) k_j-1); it leaves moving with sign v_out = sign((u_j - u_j+1) k_j+1).
# A one-sided hook works only if the seat comes in from one side and leaves back the same way: v_out = -v_in.
L3 = ['open-hook check (peg, v_in, v_out, ok):']; bad = 0
for j in range(N):
    vin = np.sign((u[j] - u[j - 1]) * K[j - 1]) if j > 0 else None
    vout = np.sign((u[j] - u[j + 1]) * K[j + 1]) if j < N - 1 else None
    ok = vin is None or vout is None or vout == -vin
    bad += not ok; L3.append(f'  {j+1:2d} {vin} {vout} {"ok" if ok else "NEEDS a closed seat (peg must be trapped)"}')
L3.append(f'pegs needing a closed (two-sided) seat: {bad}')
print('\n'.join(L3)); open(H + 'rolling_bar_Vase.txt', 'a').write('\n'.join(L3) + '\n')
