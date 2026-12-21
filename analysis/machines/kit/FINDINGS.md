# Standard-curve kit (French-curve idea), 20 Dec 2026

Test: each outline as 14 smoothly joined arcs. Free radii are the target. Then every arc must use one of K shared radii (a kit of K curve pieces), compared with a kit fitted without that vessel (leave-one-out) and a plain geometric series of radii. Results in curve_kit_14.txt (rms / max µm). The table lists shared kits for K = 4, 6, 8 and 12.

| Vessel | Free | K=4 | K=6 | K=8 | K=12 |
|---|---|---|---|---|---|
| PV001 | 40 | 109 | 318 | 96 | 167 |
| Vase-2 | 24 | 374 | 233 | 72 | 38 |
| Vase-3 | 25 | 227 | 86 | 38 | 29 |
| Vase-5 | 18 | 102 | 191 | 247 | 191 |
| Vase-1 | free fit failed | | | | |

Reading:
- A kit of 4–8 pieces costs 3–10× the free-fit error. Even 12 pieces (nearly one per arc) only reaches free-fit level on Vase-2 and Vase-3.
- The shared kit does not beat a plain series consistently, and leave-one-out is about as good as shared. So there is **no sign that the vases share a standard set of curves**.
- Caveat: the snap-and-refit search is noisy (errors do not fall steadily with K, and Vase-1 failed). That makes this a weak negative, not a proof.
