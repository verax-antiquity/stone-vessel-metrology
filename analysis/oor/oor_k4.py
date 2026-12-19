import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, numpy as np, io, contextlib, sys
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()): import oor_sym as O
D = O.D; K = 6; rng = np.random.default_rng(2)
four = ['UC15682', 'UC6192-lo', 'UC6226-lo', 'UC4978-lo']
def fit(a, p):
    M = np.c_[[np.ones_like(a)] + sum([[np.cos(k*a), np.sin(k*a)] for k in range(1, K+1)], [])].T
    c = np.linalg.lstsq(M, p, rcond=None)[0]; return M, c[1::2] + 1j*c[2::2]
print("lobe position: 0 deg = a bulge sits on the handle line, 45 = bulges between the handles")
rows = []
for n, v in O.out.items():
    if v['hline'] is None or n.startswith(('SYN','MASK')): continue
    a = np.array(D[n]['a']); p = np.array(D[n]['pat']); M, C = fit(a, p)
    pk = np.degrees(np.angle(C[3])) / 4                     # a bulge (max radius) of the k=4 part
    rel = abs(((pk - v['hline'] + 45) % 90) - 45)          # 0..45
    # chance for this coverage: random k4 phase, other harmonics random
    sims = []
    for _ in range(300):
        c = np.zeros(2*K+1)
        for k in range(2, K+1):
            ph = rng.uniform(0, 2*np.pi); A = rng.rayleigh(1.0)/k; c[2*k-1], c[2*k] = A*np.cos(ph), A*np.sin(ph)
        _, Cs = fit(a, M @ c + rng.normal(0, 0.05, len(a)))
        sims.append(abs(((np.degrees(np.angle(Cs[3]))/4 - v['hline'] + 45) % 90) - 45))
    rows.append((n, abs(C[3])*1e3, abs(C[1])*1e3, rel, np.mean(np.array(sims) < 10), np.mean(np.array(sims) > 35)))
    tag = '  <- four-lobed' if n in four else ''
    print(f"{n:18s} 4-lobe {abs(C[3])*1e3:4.0f} um (oval {abs(C[1])*1e3:4.0f}) | bulge vs handle line {rel:4.1f} deg{tag}")
r = np.array([x[3] for x in rows if not x[0].endswith('lo-pub') and x[0] != 'vase-5-WM' and x[1] > 30])
print(f"\njars with 4-lobe > 30 um: {len(r)}; on handles (<10 deg) {np.sum(r<10)}, between (>35) {np.sum(r>35)}; chance ~{np.mean([x[4] for x in rows]):.2f} / {np.mean([x[5] for x in rows]):.2f} each")
