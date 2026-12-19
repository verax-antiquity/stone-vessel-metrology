"""Summarise wall-thickness maps: T[z][angle] in mm (72 x 5 deg bins)."""
import json, glob, sys, numpy as np
rows = []
for f in sorted(glob.glob(sys.argv[1] + '/*.json')):
    d = json.load(open(f)); T = np.array(d['T'], float); a = np.radians(np.array(d['ang'], float))
    good = np.isfinite(T).mean(1) > 0.6
    T = T[good]
    if len(T) < 5: print(d['name'], 'too few'); continue
    med = np.nanmedian(T)
    rng = np.nanmedian(np.nanmax(T, 1) - np.nanmin(T, 1))          # around each slice
    c1 = []; c2 = []; ph = []
    for t in T:
        k = np.isfinite(t); x = t[k] - t[k].mean()
        C1 = 2*np.mean(x*np.exp(-1j*a[k])); C2 = 2*np.mean(x*np.exp(-2j*a[k]))
        c1.append(abs(C1)); c2.append(abs(C2)); ph.append(np.angle(C1))
    ph = np.array(ph); R = abs(np.mean(np.exp(1j*ph)))           # does the thin side stay put up the jar?
    prof = np.nanmedian(T, 1)
    rows.append((d['name'], med, rng, np.median(c1), np.median(c2), R, prof.min(), prof.max(), good.sum()))
print(f"{'jar':12s} {'wall mm':>7s} {'around range':>12s} {'1/turn (off-centre)':>19s} {'2/turn':>7s} {'thin side steady':>16s}  wall up the jar min-max")
for r in rows:
    print(f"{r[0]:12s} {r[1]:7.2f} {r[2]:12.2f} {r[3]:19.3f} {r[4]:7.3f} {r[5]:16.2f}  {r[6]:.2f}-{r[7]:.2f}  (n {r[8]})")
