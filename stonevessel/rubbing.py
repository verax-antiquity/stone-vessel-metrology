"""'Raking light' pictures of a jar surface, for reading by eye.

The wall is unrolled flat (left-right = around the jar, in mm; up-down = height,
in mm), the tiny bumps left after removing the overall shape are exaggerated,
and the result is lit from the side like a stone under a low lamp.
Usage: python -m stonevessel.rubbing  (writes docs/visual_guide.png)
"""
from .paths import WORK
import json, numpy as np
import matplotlib; matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.colors import LightSource
from scipy.ndimage import gaussian_filter
from .strokes import prepare


def unroll(Z, E, R, width_mm=60.0, height_mm=45.0, z0=None, res=0.1):
    """Resample a residual map to a flat mm grid (arc length x height)."""
    F, ok, dcol = prepare(E)
    F[:, ~ok] = np.nan
    z0 = Z[len(Z) // 2] - height_mm / 2 if z0 is None else z0
    zz = np.arange(z0, z0 + height_mm, res)
    xx = np.arange(0, width_mm, res)
    img = np.full((len(zz), len(xx)), np.nan)
    for i, z in enumerate(zz):
        j = np.argmin(np.abs(Z - z))
        if abs(Z[j] - z) > 0.5:
            continue
        th = xx / (np.pi / 180 * R[j]) / dcol           # mm of arc -> column
        cols = np.arange(F.shape[1])
        img[i] = np.interp(th, cols, np.nan_to_num(F[j], nan=0.0))
    return img, xx, zz


def shade(ax, img, xx, zz, title):
    ls = LightSource(azdeg=270, altdeg=30)           # low light from the left
    gap = ~np.isfinite(img)
    im = gaussian_filter(np.nan_to_num(img - np.nanmean(img)), 1.0)
    dx = xx[1] - xx[0]
    gx, gy = np.gradient(im, dx)
    exag = 0.5 / (np.std(np.hypot(gx, gy)[~gap]) + 1e-12)   # same visual contrast for every panel
    sh = ls.hillshade(im, vert_exag=exag, dx=dx, dy=zz[1] - zz[0])
    sh[gap] = np.nan
    ax.imshow(sh, cmap="gray", origin="lower", extent=[xx[0], xx[-1], zz[0], zz[-1]], vmin=0, vmax=1)
    ax.set_title(title, fontsize=10)
    ax.set_xlabel("around the jar (mm)"); ax.set_ylabel("height (mm)")


def synthetic(kind, nz=150, nt=1440, R=35.0, seed=1):
    rng = np.random.default_rng(seed)
    Z = np.arange(nz) * 0.4
    th = np.arange(nt) * 360 / nt
    E = gaussian_filter(rng.normal(0, 0.002, (nz, nt)), (1, 2))   # scanner-like noise
    if kind == "long":
        c = np.cumsum(rng.uniform(3, 9, 200)); c = c[c < 360]
        for ci in c:
            E -= 0.006 * np.exp(-((th - ci + 180) % 360 - 180) ** 2 / (2 * 1.5 ** 2))[None]
    if kind == "patches":
        z = 0.0
        while z < Z[-1]:
            L = rng.uniform(3, 7); rows = (Z >= z) & (Z < z + L)
            c = np.cumsum(rng.uniform(3, 9, 200)); c = c[c < 360]
            s = np.zeros(nt)
            for ci in c:
                s -= 0.006 * np.exp(-((th - ci + 180) % 360 - 180) ** 2 / (2 * 1.5 ** 2))
            E[rows] += s[None]
            z += L
    return Z, E, np.full(nz, R)


def main(out="docs/visual_guide.png"):
    A = json.load(open("results/strokes/strokes.json"))
    B = json.load(open("results/strokes1225/strokes.json"))

    def real(path, name, table):
        d = np.load(path); Z, E = d["Z"], d["E"].astype(float)
        t = table[name]["width_trend"]
        R = np.interp(Z, [x["z"] for x in t], [x["radius_mm"] for x in t])
        return Z, E, R

    panels = [
        ("A. MADE-UP reference: long full-height strokes\n(a tool dragged the whole height, jar turned between)", synthetic("long")),
        ("B. MADE-UP reference: short strokes in rows\n(short stroke, turn, repeat; next row above)", synthetic("patches")),
        ("C. Scanner only (Keyence calibration ball)\nwhat the scanner adds by itself", None),
        ("D. Petrie jar UC15603 (Keyence), body only", real("results/protected/UC15603-lo_field.npz", "UC15603-lo", A) + ((12, 47),)),
        ("E. Petrie jar UC6347 (Revopoint)", real("results/p1225_prot/UC6347_field.npz", "UC6347", B) + ((10, 50),)),
        ("F. Precise vase 'Vase-5' (UnchartedX)", real("results/protected/Vase-5_field.npz", "Vase-5", A) + ((25, 70),)),
    ]
    fig, axs = plt.subplots(2, 3, figsize=(18, 11))
    for ax, (title, data) in zip(axs.flat, panels):
        if data is None:
            d = np.load("results/protected/sphere-lo_field.npz"); Z, E = d["Z"], d["E"].astype(float)
            R = np.sqrt(np.maximum(12.7 ** 2 - (Z - (Z[0] + Z[-1]) / 2) ** 2, 4))
            img, xx, zz = unroll(Z, E, R, width_mm=30, height_mm=12)
        else:
            Z, E, R = data[:3]
            if len(data) > 3:
                img, xx, zz = unroll(Z, E, R, height_mm=data[3][1] - data[3][0], z0=data[3][0])
            else:
                img, xx, zz = unroll(Z, E, R)
        shade(ax, img, xx, zz, title)
    fig.suptitle("Each panel: a patch of wall unrolled flat (like peeling the label off) and lit from the left, bumps exaggerated thousands of times.\n"
                 "Rings running evenly round the jar (lathe marks) are removed with the jar's shape, so this view cannot show them. Grey = no scan data.", fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.94])
    fig.savefig(out, dpi=110)




# ---------------------------------------------------------------- ring view
def raw_radius_map(mesh_path, n_theta=1440, dz=0.2):
    """Radius r(theta, z) without removing anything (keeps rings)."""
    from .io import load_mesh
    from .batch import guess_scale
    from .axis import find_axis, align_to_axis
    from .sections import radial_samples
    m = load_mesh(mesh_path); m.apply_scale(guess_scale(m))
    o, a = find_axis(m); m = align_to_axis(m, o, a)
    H = m.bounds[1, 2]
    Z, Rm = [], []
    for z in np.arange(0.03 * H, 0.97 * H, dz):
        r = radial_samples(m, z, n_theta)
        if r is None or np.isfinite(r).mean() < 0.6:
            continue
        Z.append(z); Rm.append(r)
    return np.array(Z), np.array(Rm)


def ring_map(Z, Rm, smooth_mm=2.5, max_order=3):
    """Keep detail along the height (rings) and around; remove the jar's shape.
    Shape = per-column smooth along height (profile) + per-row orders 1..3 (offset, oval)."""
    from scipy.signal import savgol_filter
    dz = np.median(np.diff(Z))
    R = Rm.copy()
    good = np.isfinite(R)
    Rf = np.where(good, R, np.nanmean(R, axis=1, keepdims=True))
    w = int(2 * smooth_mm / dz) | 1                      # cubic fit over ~5 mm follows the curve of the wall
    base = savgol_filter(Rf, max(w, 7), 3, axis=0, mode="interp")
    D = Rf - base
    n = D.shape[1]; th = np.arange(n) * 2 * np.pi / n
    for i in range(len(D)):
        F = np.fft.rfft(D[i]); F[1:max_order + 1] = 0; D[i] = np.fft.irfft(F, n)
    D[~good] = np.nan
    return D


def ring_panel(ax_img, ax_tr, Z, D, Rmean, title, width_mm=60.0, zwin=None):
    dz = np.median(np.diff(Z))
    if zwin is not None:
        k = (Z >= zwin[0]) & (Z <= zwin[1]); Z, D = Z[k], D[k]
    n = D.shape[1]
    ncol = int(width_mm / (2 * np.pi * Rmean) * n)
    img = D[:, :ncol]
    xx = np.arange(ncol) * 2 * np.pi * Rmean / n
    gap = ~np.isfinite(img)
    im = np.nan_to_num(img)
    ls = LightSource(azdeg=0, altdeg=30)                  # light from the top: rings stand out
    gx, gy = np.gradient(im, xx[1] - xx[0], dz)
    exag = 0.5 / (np.std(np.hypot(gx, gy)[~gap]) + 1e-12)
    sh = ls.hillshade(im, vert_exag=exag, dx=xx[1] - xx[0], dy=dz); sh[gap] = np.nan
    ax_img.imshow(sh, cmap="gray", origin="lower", aspect="auto", extent=[xx[0], xx[-1], Z[0], Z[-1]], vmin=0, vmax=1)
    ax_img.set_title(title, fontsize=10); ax_img.set_xlabel("around the jar (mm)"); ax_img.set_ylabel("height (mm)")
    trace = np.nanmean(D, axis=1) * 1000                  # average all the way round = the ring part
    trace -= np.nanmean(trace)
    ax_tr.plot(trace, Z, lw=0.8)
    ax_tr.axvline(0, color="k", lw=0.5)
    ax_tr.set_ylim(Z[0], Z[-1]); ax_tr.set_xlabel("ring depth (um)\n(averaged all round)")
    ax_tr.set_title(f"rings: {np.nanstd(trace):.1f} um rms", fontsize=9)


def synthetic_rings(kind, nz=225, nt=1440, R=35.0, seed=3):
    rng = np.random.default_rng(seed)
    Z = np.arange(nz) * 0.2
    Rm = R + gaussian_filter(rng.normal(0, 0.002, (nz, nt)), (1, 2))
    if kind == "lathe":
        Rm += 0.004 * np.sin(2 * np.pi * Z / 0.8)[:, None] + 0.002 * np.sin(2 * np.pi * Z / 2.3)[:, None]
    return Z, Rm


def ring_figure(out="docs/ring_view.png"):
    S = WORK
    cases = [
        ("A. MADE-UP lathe: fine turning rings", synthetic_rings("lathe"), None),
        ("B. MADE-UP no rings (scanner noise only)", synthetic_rings("none"), None),
        ("C. Scanner only: Keyence calibration ball", (S + "/ref/sphere-lo.stl",), None),
        ("D. Petrie UC15603 (Keyence), body only", (S + "/x/all/UC15603-lo.stl",), (12, 47)),
        ("E. Petrie UC6347 (Revopoint), body only", (S + "/p1225/pub/UC6347.stl",), (8, 50)),
        ("F. Precise 'Vase-5' (UnchartedX), body", (S + "/x/all/Vase-5.stl",), (20, 75)),
    ]
    fig = plt.figure(figsize=(20, 12))
    gs = fig.add_gridspec(2, 6, width_ratios=[3, 1] * 3)
    for k, (title, data, zwin) in enumerate(cases):
        r, c = divmod(k, 3)
        a1 = fig.add_subplot(gs[r, 2 * c]); a2 = fig.add_subplot(gs[r, 2 * c + 1], sharey=a1)
        if len(data) == 1:
            import os
            cache = "results/rings/" + os.path.basename(data[0])[:-4] + "_raw.npz"
            if os.path.exists(cache):
                d = np.load(cache); Z, Rm = d["Z"], d["R"]
            else:
                Z, Rm = raw_radius_map(data[0]); os.makedirs("results/rings", exist_ok=True)
                np.savez_compressed(cache, Z=Z, R=Rm.astype(np.float32))
        else:
            Z, Rm = data
        if "ball" in title:
            mid = (Z[0] + Z[-1]) / 2; k_ = np.abs(Z - mid) < 6; Z, Rm = Z[k_], Rm[k_]
        D = ring_map(Z, Rm)
        Rmean = float(np.nanmedian(Rm))
        ring_panel(a1, a2, Z, D, Rmean, title, width_mm=min(60.0, 2 * np.pi * Rmean * 0.9), zwin=zwin)
    fig.suptitle("RING VIEW: wall unrolled flat, lit from the TOP so anything running round the jar shows as horizontal lines.\n"
                 "Right of each picture: the wall's average in/out at each height, all the way round (a lathe leaves a steady wiggle here).", fontsize=12)
    fig.tight_layout(rect=[0, 0, 1, 0.93]); fig.savefig(out, dpi=100)


if __name__ == "__main__":
    import sys
    if "rings" in sys.argv:
        ring_figure()
    else:
        main()
