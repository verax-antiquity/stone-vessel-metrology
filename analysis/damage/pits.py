"""Native-resolution pitting map. CLI: python pits.py MESH OUT_PREFIX
Frame as stonevessel.extra (axis + centre line). Outer-wall vertices (handle zones +-25 deg and the top/bottom 3%
dropped), unrolled to (arc length s, height z). In 2 x 2 mm patches a quadratic surface is fitted to the radius;
residuals = local texture with the jar's shape and its gentle bends removed.
Pit = point more than 4x the scan's robust noise below its patch surface, in a cluster of >= 3 points.
Per patch: rms texture, skew (pits make it negative), pit count. Writes OUT_PREFIX.json and OUT_PREFIX.png."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import REPO
import sys, json, numpy as np
sys.path.insert(0, REPO)
from stonevessel.extra import frame, cluster
from scipy.spatial import cKDTree
mesh_path, out = sys.argv[1], sys.argv[2]
m, hd, zs = frame(mesh_path); hs = cluster(hd); v = m.vertices
r = np.hypot(v[:, 0], v[:, 1]); th = np.degrees(np.arctan2(v[:, 1], v[:, 0])) % 360; z = v[:, 2]
zb, zt = z.min(), z.max(); H = zt - zb
# outer wall only: within 1.5 mm of the max radius at that height/angle cell
key = (np.floor(z / 1.0) * 1000 + np.floor(th / 2)).astype(int)
order = np.argsort(key); ks, idx = np.unique(key[order], return_index=True); rmax = np.maximum.reduceat(r[order], idx)
rm = np.empty_like(r); rm[order] = np.repeat(rmax, np.diff(np.r_[idx, len(r)]))
ok = (r > rm - 1.5) & (z > zb + 0.03*H) & (z < zt - 0.03*H)
for h in hs: ok &= np.abs(((th - h + 180) % 360) - 180) >= 25
R0 = np.median(r[ok]); s = np.radians(th) * R0
P = np.c_[s[ok], z[ok], r[ok]]
res = np.full(len(P), np.nan); cell = (np.floor(P[:, 0] / 2) * 10000 + np.floor(P[:, 1] / 2)).astype(int)
patches = []
for c in np.unique(cell):
    i = np.where(cell == c)[0]
    if len(i) < 25: continue
    x, y = P[i, 0] - P[i, 0].mean(), P[i, 1] - P[i, 1].mean()
    A = np.c_[np.ones_like(x), x, y, x*x, x*y, y*y]; w = np.ones(len(i))
    for _ in range(4):                      # robust, so a pit does not drag its own patch surface
        cf = np.linalg.lstsq(A * w[:, None], P[i, 2] * w, rcond=None)[0]; e = P[i, 2] - A @ cf
        sg = 1.48 * np.median(abs(e)) + 1e-6; w = 1 / np.sqrt(1 + (e / (2.5 * sg))**2)
    res[i] = e
    patches.append((c, P[i, 0].mean(), P[i, 1].mean(), len(i)))
good = np.isfinite(res); noise = 1.48 * np.median(abs(res[good]))
low = good & (res < -4 * noise)
# cluster: >= 3 low points within 0.5 mm of each other
T = cKDTree(P[low, :2]); nb = np.array([len(q) for q in T.query_ball_point(P[low, :2], 0.5)]) if low.sum() else np.array([])
pit = np.zeros(len(P), bool); pit[np.where(low)[0][nb >= 3]] = True
rows = []
for c, sx, zy, n in patches:
    i = cell == c; e = res[i]; e = e[np.isfinite(e)]
    sk = np.mean((e - e.mean())**3) / (e.std()**3 + 1e-12)
    rows.append(dict(s=float(sx), z=float(zy), n=int(n), rms_um=float(e.std()*1e3), skew=float(sk), pits=int(pit[i].sum())))
spacing = np.median(cKDTree(P[:, :2]).query(P[:, :2], 2)[0][:, 1])
summ = dict(name=mesh_path.split('/')[-1][:-4], points=int(ok.sum()), spacing_mm=float(spacing), noise_um=float(noise*1e3),
            pit_points=int(pit.sum()), pit_share_pct=float(100 * pit.mean()),
            rms_median_um=float(np.median([q['rms_um'] for q in rows])), rms_p90_um=float(np.percentile([q['rms_um'] for q in rows], 90)),
            skew_median=float(np.median([q['skew'] for q in rows])), patches=len(rows),
            patches_with_pits_pct=float(100 * np.mean([q['pits'] > 0 for q in rows])),
            deepest_pit_um=float(res[pit].min()*1e3) if pit.any() else 0.0)
# where are pits: lower/upper half
zz = (P[:, 1] - zb) / H
summ['pit_pct_lower_half'] = float(100 * pit[zz < .5].mean()); summ['pit_pct_upper_half'] = float(100 * pit[zz >= .5].mean())
json.dump(dict(summary=summ, patches=rows), open(out + '.json', 'w'))
print(json.dumps(summ, indent=1))
import matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
fig, ax = plt.subplots(1, 2, figsize=(14, 6), sharey=True)
g = good & ~pit
ax[0].scatter(P[g, 0], P[g, 1], c=np.clip(res[g]*1e3, -60, 60), cmap='gray', s=0.3, vmin=-60, vmax=60)
ax[0].scatter(P[pit, 0], P[pit, 1], c='red', s=2)
ax[0].set_title(f"{summ['name']}: surface texture, unrolled (dark = low, red = pit)"); ax[0].set_xlabel('around the jar (mm)'); ax[0].set_ylabel('height (mm)')
sc = ax[1].scatter([q['s'] for q in rows], [q['z'] for q in rows], c=[q['rms_um'] for q in rows], cmap='magma', s=14, marker='s',
                   vmin=0, vmax=max(40, summ['rms_p90_um']))
plt.colorbar(sc, ax=ax[1], label='roughness in each 2x2 mm patch (um rms)'); ax[1].set_title('roughness map (bright = rough)'); ax[1].set_xlabel('around the jar (mm)')
for a in ax: a.set_aspect('equal')
fig.tight_layout(); fig.savefig(out + '.png', dpi=110)
