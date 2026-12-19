"""Peak test on the lobe spectra (lobes.json). Coherence up the height turned out not to be selective (any smooth
body is coherent), so here: does any k (or comb N, 2N, 3N, as an indexed facet set would give) stand above the jar's
smooth spectrum, and does the same k repeat in a second capture of the same jar?
Smooth spectrum = straight line in log(amp) vs log(k), fitted robustly. Excess = amp / line.
Leakage check: the SYN copies (perfect jar + noise, same gaps) show what the handle gaps alone produce."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import ANALYSIS
import json, numpy as np
D = json.load(open(ANALYSIS + '/machine/lobes.json')); K = np.array(D[next(iter(D))]['K'])
def excess(n):
    a = np.array(D[n]['amp']); x, y = np.log(K), np.log(a); w = np.ones_like(x)
    for _ in range(5):
        c = np.polyfit(x, y, 1, w=w); r = y - np.polyval(c, x); s = 1.48*np.median(abs(r)); w = 1/np.sqrt(1 + (r/(2*s))**2)
    return np.exp(r), c[0]
ex = {n: excess(n) for n in D}
print("scan | slope | k with excess > 2.5x the smooth spectrum | best comb N (N,2N,3N mean excess)")
for n in sorted(D):
    e, sl = ex[n]; pk = [int(k) for k, v in zip(K, e) if v > 2.5]
    comb = {N: np.mean([e[K == m][0] for m in (N, 2*N, 3*N) if m in K]) for N in range(3, 14)}
    bN = max(comb, key=comb.get)
    print(f"{n:22s} | {sl:+.2f} | {pk} | N={bN} {comb[bN]:.2f}")
pairs = [('UC14996-hi-pub', 'UC14996-lo-pub'), ('UC15603-hi-pub', 'UC15603-lo-pub'), ('UC15604-hi-pub', 'UC15604-lo-pub'),
         ('UC15606-hi-pub', 'UC15606-lo-pub'), ('UC5408A-hi-pub', 'UC5408A-lo-pub'), ('UC4354-hi-pub', 'UC4354-lo-pub'),
         ('UC15626-hi-pub', 'UC15626-lo-pub'), ('UC15607-hi-30deg-pub', 'UC15607-lo-30deg-pub'), ('UC4356-hi-pub', 'UC4356-lo-30deg-pub'),
         ('Vase-5', 'vase-5-WM')]
print("\nrepeat check: k with excess > 2 in BOTH captures (k=4 is the handle dip pattern)")
for a, b in pairs:
    both = [int(k) for k, x, y in zip(K, ex[a][0], ex[b][0]) if x > 2 and y > 2]
    ca = np.corrcoef(np.log(ex[a][0]), np.log(ex[b][0]))[0, 1]
    print(f"  {a[:8]:9s} {both}   spectrum-shape correlation {ca:+.2f}")
syn = [n for n in D if n.startswith('SYN')]
print("\nSYN (gaps + noise only) k with excess > 2:", {n: [int(k) for k, v in zip(K, ex[n][0]) if v > 2] for n in syn})
