"""Pictures of the handle dip, for reading by eye. Per jar, three views:
 1 looking down: the real outline at the dip's deepest height (black) against a perfect circle (grey dashes),
   with the difference blown up so it can be seen; handles drawn where they are.
 2 the jar unrolled like a label: across = angle round the jar, up = height; colour = how far the surface is
   in (blue) or out (red) from the slice's average; grey columns = the handles (not measured).
 3 side view: the outline seen through a handle (blue) and seen 90 deg round (red), drawn as how far each is
   from the average radius at that height."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import ANALYSIS
import sys, numpy as np, matplotlib; matplotlib.use('Agg'); import matplotlib.pyplot as plt
sys.path.insert(0, ANALYSIS + '/dipviz'); from dip_tests import load, dist
S, out = sys.argv[1], sys.argv[2]; jars = sys.argv[3:]
fig, ax = plt.subplots(len(jars), 3, figsize=(16, 5.2*len(jars)), gridspec_kw=dict(width_ratios=[1, 1.6, 0.9]))
for row, (n, title) in enumerate(j.split('=') for j in jars):
    a, P, z, hs = load(n); dmin = np.min([dist(a, h) for h in hs], 0)
    dzone = (dmin > 25) & (dmin < 55); rzone = (dmin > 70) & (dmin < 110)
    dip = P[dzone].mean(0) - P[rzone].mean(0); k = int(np.argmin(dip)); dev = (P - P.mean(0)) * 1e3
    # 1 top view
    A = ax[row, 0]; R0 = P[:, k].mean(); ex = 0.25 * R0 / max(1e-3, np.abs(P[:, k] - R0).max())
    th = np.radians(np.r_[a, a[0] + 360]); rr = np.r_[P[:, k], P[0, k]]
    # break the line over the handle gaps
    gaps = np.where(np.diff(np.degrees(th)) > 30)[0]; seg = np.split(np.arange(len(th)), gaps + 1)
    t = np.linspace(0, 2*np.pi, 400); A.plot(R0*np.cos(t), R0*np.sin(t), '--', c='0.6', label='perfect circle')
    for s_ in seg:
        r_ = R0 + (rr[s_] - R0) * ex; A.plot(r_*np.cos(th[s_]), r_*np.sin(th[s_]), 'k', lw=2)
    A.plot([], [], 'k', lw=2, label=f'real outline\n(differences x{ex:.0f})')
    for h in hs:
        hr = np.radians(h); A.plot([R0*np.cos(hr), 1.35*R0*np.cos(hr)], [R0*np.sin(hr), 1.35*R0*np.sin(hr)], c='tab:orange', lw=10, alpha=.6, solid_capstyle='butt')
        A.text(1.5*R0*np.cos(hr), 1.5*R0*np.sin(hr), 'handle', ha='center', va='center', color='tab:orange')
    A.set_aspect('equal'); A.axis('off'); A.set_xlim(-1.7*R0, 1.7*R0); A.set_ylim(-1.7*R0, 1.7*R0)
    A.set_title(f'{title}: looking down, {z[k]:.0f} mm up\nflattened either side of each handle (dip {dip[k]*1e3:.0f} um)', fontsize=10)
    A.legend(loc='lower center', fontsize=8, frameon=False, bbox_to_anchor=(.5, -.08))
    # 2 unrolled map
    A = ax[row, 1]; lim = np.percentile(np.abs(dev), 98)
    full = np.full((360, len(z)), np.nan); idx = np.round(a).astype(int) % 360
    for i, ii in enumerate(idx): full[ii] = dev[i]
    # fill each measured angle to the next measured one (grid is 3 deg)
    for d_ in range(360):
        if np.isnan(full[d_, 0]) and dmin[np.argmin(np.abs((a - d_ + 180) % 360 - 180))] > 26: full[d_] = full[d_-1]
    im = A.imshow(full.T, origin='lower', aspect='auto', cmap='RdBu_r', vmin=-lim, vmax=lim, extent=[0, 360, z[0], z[-1]])
    for h in hs:
        for o in (-360, 0, 360): A.axvspan(h - 25 + o, h + 25 + o, color='0.75')
        A.text(h % 360, z[-1] - 2, 'handle', ha='center', va='top', fontsize=9)
    A.set_xlim(0, 360)
    A.set_xlabel('angle round the jar (deg)'); A.set_ylabel('height (mm)')
    A.set_title('jar unrolled like a label: blue = sunk in, red = sticks out', fontsize=10)
    plt.colorbar(im, ax=A, label='in / out from round (um)', fraction=.04)
    # 3 side profiles
    A = ax[row, 2]
    A.plot(P[dzone].mean(0)*1e3 - P.mean(0)*1e3, z, c='tab:blue', lw=2, label='beside the handles (25-55 deg)')
    A.plot(P[rzone].mean(0)*1e3 - P.mean(0)*1e3, z, c='tab:red', lw=2, label='90 deg away from handles')
    A.axvline(0, c='0.6', ls='--'); A.set_xlabel('in / out from the average (um)'); A.set_ylabel('height (mm)')
    A.set_title('side view: beside handles (blue) vs 90 deg away (red)\nleft of the dashed line = sunk in', fontsize=10); A.legend(fontsize=8)
fig.tight_layout(); fig.savefig(out, dpi=110)
