import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, numpy as np, sys
sys.path.insert(0, WORK)
D = json.load(open(S := WORK + '/oor_an.json'))
import oor_sym as O   # re-runs the print; fine
rng = np.random.default_rng(1); K = 6; rels = []
for n, v in O.out.items():
    if v['rel'] is None or n.startswith(('SYN','MASK')) or n in ('UC14996-lo-pub','UC15603-lo-pub','UC15604-lo-pub','UC15606-lo-pub','vase-5-WM'): continue
    a = np.array(D[n]['a']); M = np.c_[[np.ones_like(a)] + sum([[np.cos(k*a), np.sin(k*a)] for k in range(1, K+1)], [])].T
    for _ in range(300):
        # random pattern with the same size spectrum as this jar's, random phases
        c = np.zeros(2*K+1)
        for k in range(2, K+1):
            ph = rng.uniform(0, 2*np.pi); A = rng.rayleigh(1.0) / k
            c[2*k-1], c[2*k] = A*np.cos(ph), A*np.sin(ph)
        p = M @ c + rng.normal(0, 0.05, len(a))
        f = np.linalg.lstsq(M, p, rcond=None)[0]; th = np.degrees(np.arctan2(f[4], f[3]) / 2)
        rels.append(abs(((th - v['hline'] + 90) % 180) - 90))
r = np.array(rels)
print(f"\nMONTE CARLO (random ovals, same angle coverage): within 20 of handles {np.mean(r<20):.2f}, across {np.mean(r>70):.2f}, between {np.mean((r>=20)&(r<=70)):.2f}")
from scipy.stats import binomtest
p0 = np.mean((r<20)|(r>70)); print("p0 aligned-or-across", round(p0,2), "observed 14/19, p =", binomtest(14, 19, p0, alternative='greater').pvalue)
