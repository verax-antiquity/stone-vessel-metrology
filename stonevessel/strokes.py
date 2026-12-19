"""How long are the vertical tool marks, and does their width change?

Works on the residual map E[z, theta] (radius minus a smooth fit, mm) that
lugzone.lug_field makes and protected.py saves as *_field.npz.

  1. High-pass each row in theta so only stripe-scale detail is left.
  2. Row-to-row correlation matrix C[i, j] (small sideways shift allowed, so a
     slightly leaning or drifting stroke still counts). A vertical stroke makes
     rows i and j alike for as long as the stroke runs:
        strokes the full height  -> C high everywhere
        strokes per profile curve -> C in blocks, block edges at the curve joins
        short strokes             -> C high only near the diagonal
  3. decay(dz): mean C at height separation dz, against a shuffled null.
     L_half = separation where the excess over null falls to half its
     short-range value = typical continuous stroke length.
  4. Breaks: heights where rows below stop resembling rows above (a lift or a
     re-set of the tool). Found per angular sector too: breaks at the same
     height all round = a stage / curve change; breaks at scattered heights =
     individual lifts.
  5. Width: inside each unbroken band, stack the rows, find the stripes, and
     measure each stripe's full width at half maximum, in degrees and in mm of
     arc (using the wall radius there).
"""
import json, os, sys, glob
import numpy as np

COL_DEG = None  # set from map width


def _gauss_smooth_rows(E, sigma_cols):
    k = int(3 * sigma_cols)
    g = np.exp(-0.5 * (np.arange(-k, k + 1) / sigma_cols) ** 2)
    g /= g.sum()
    out = np.empty_like(E)
    for i, row in enumerate(E):
        out[i] = np.convolve(np.r_[row[-k:], row, row[:k]], g, "valid")
    return out


def prepare(E, hp_deg=12.0, min_valid=0.9, clip=True):
    """Fill small gaps, high-pass in theta, keep columns valid in most rows."""
    n = E.shape[1]
    dcol = 360.0 / n
    valid = np.isfinite(E)
    colok = valid.mean(0) >= min_valid
    F = np.where(valid, E, 0.0)
    F = F - _gauss_smooth_rows(F, hp_deg / dcol)
    med = np.median(F[:, colok]); mad = np.median(np.abs(F[:, colok] - med)) * 1.4826 + 1e-12
    if clip:
        F = np.clip(F, med - 4 * mad, med + 4 * mad)
    F[~valid] = np.nan
    return F, colok, dcol


def corr_matrix(F, colok, max_shift=2):
    X = F[:, colok]
    X = np.where(np.isfinite(X), X, 0.0)
    X = X - X.mean(1, keepdims=True)
    X /= (np.linalg.norm(X, axis=1, keepdims=True) + 1e-12)
    C = X @ X.T
    for s in range(1, max_shift + 1):            # tolerate lean / drift
        C = np.maximum(C, X @ np.roll(X, s, axis=1).T)
        C = np.maximum(C, X @ np.roll(X, -s, axis=1).T)
    return C


def null_matrix(F, colok, rng, max_shift=2):
    G = F.copy()
    for i in range(len(G)):
        G[i] = np.roll(G[i], rng.integers(G.shape[1]))
    return corr_matrix(G, colok, max_shift)


def decay(C, dz):
    n = len(C)
    lags = np.arange(1, n)
    return lags * dz, np.array([np.mean(np.diag(C, k)) for k in lags])


def half_length(lag_mm, c, c0, first_mm=1.0):
    """Separation where the excess correlation falls to half of its value at ~first_mm."""
    ex = c - c0
    i0 = np.searchsorted(lag_mm, first_mm)
    ref = ex[i0]
    if ref <= 0:
        return 0.0, ref
    below = np.where(ex[i0:] < 0.5 * ref)[0]
    return (float(lag_mm[i0 + below[0]]) if len(below) else float(lag_mm[-1])), float(ref)


def cross_profile(C, dz, w_mm=3.0):
    """X(z) = mean C across z (below vs above) / mean C within each side."""
    w = max(2, int(round(w_mm / dz)))
    n = len(C)
    X = np.full(n, np.nan)
    for i in range(w, n - w):
        a = slice(i - w, i); b = slice(i, i + w)
        cross = C[a, b].mean()
        within = 0.5 * (C[a, a][np.triu_indices(w, 1)].mean() + C[b, b][np.triu_indices(w, 1)].mean())
        X[i] = cross / (within + 1e-12)
    return X


def find_breaks(X, Z, thresh=0.5, min_gap_mm=3.0):
    br = []
    for i in range(1, len(X) - 1):
        if np.isfinite(X[i]) and X[i] < thresh and X[i] <= np.nanmin(X[max(0, i - 3):i + 4]):
            if not br or Z[i] - br[-1] > min_gap_mm:
                br.append(float(Z[i]))
    return br


def sector_breaks(F, colok, Z, dz, n_sec=8, thresh=0.5):
    n = F.shape[1]; per = n // n_sec
    out = []
    for s in range(n_sec):
        sl = np.zeros(n, bool); sl[s * per:(s + 1) * per] = True
        ok = colok & sl
        if ok.sum() < per * 0.6:
            out.append(None); continue
        C = corr_matrix(F, ok)
        out.append(find_breaks(cross_profile(C, dz), Z, thresh))
    return out


def stripe_widths(F, colok, rows, dcol, radius_mm, prom=1.0):
    """FWHM of stripes in the stack of the given rows. Returns lists in deg and mm."""
    S = np.nanmean(F[rows], axis=0)
    S = np.where(colok, S, np.nan)
    sd = np.nanstd(S)
    w_deg = []
    n = len(S)
    for i in range(1, n - 1):
        if not (np.isfinite(S[i - 1:i + 2]).all() and S[i] > S[i - 1] and S[i] >= S[i + 1] and S[i] > prom * sd):
            continue
        half = S[i] / 2
        l = i
        while l > 0 and np.isfinite(S[l]) and S[l] > half: l -= 1
        r = i
        while r < n - 1 and np.isfinite(S[r]) and S[r] > half: r += 1
        if not (np.isfinite(S[l]) and np.isfinite(S[r])):
            continue
        # linear interpolation at half height
        fl = l + (half - S[l]) / (S[l + 1] - S[l] + 1e-12)
        fr = r - (half - S[r]) / (S[r - 1] - S[r] + 1e-12)
        w_deg.append((fr - fl) * dcol)
    w_deg = np.array(w_deg)
    return w_deg, w_deg * np.pi / 180 * radius_mm


def radius_profile(mesh_path, Z):
    """Outer radius at each height of the field, same alignment as lug_field."""
    from .io import load_mesh
    from .batch import guess_scale
    from .axis import find_axis, align_to_axis
    m = load_mesh(mesh_path); m.apply_scale(guess_scale(m))
    o, a = find_axis(m); m = align_to_axis(m, o, a)
    V = m.vertices
    r = np.hypot(V[:, 0], V[:, 1]); z = V[:, 2]
    R = np.array([np.percentile(r[np.abs(z - zz) < 0.3], 95) if (np.abs(z - zz) < 0.3).sum() > 20 else np.nan for zz in Z])
    return R


def curvature_peaks(Z, R, smooth_mm=3.0, top=4):
    ok = np.isfinite(R)
    if ok.sum() < 10 or len(Z) < 40:
        return []
    dz = np.median(np.diff(Z))
    k = max(2, int(smooth_mm / dz))
    g = np.exp(-0.5 * (np.arange(-3 * k, 3 * k + 1) / k) ** 2); g /= g.sum()
    Rs = np.convolve(np.interp(Z, Z[ok], R[ok]), g, "same")
    d1 = np.gradient(Rs, dz); d2 = np.gradient(d1, dz)
    kap = np.abs(d2) / (1 + d1 ** 2) ** 1.5
    kap[:3 * k] = 0; kap[-3 * k:] = 0
    pk = [i for i in range(1, len(kap) - 1) if kap[i] > kap[i - 1] and kap[i] >= kap[i + 1]]
    pk = sorted(pk, key=lambda i: -kap[i])[:top]
    return sorted(float(Z[i]) for i in pk)


def analyse_field(Z, E, R=None, rng_seed=0):
    rng = np.random.default_rng(rng_seed)
    F, colok, dcol = prepare(E)
    dz = float(np.median(np.diff(Z)))
    C = corr_matrix(F, colok)
    Cn = null_matrix(F, colok, rng)
    lag, c = decay(C, dz)
    _, cn = decay(Cn, dz)
    c0 = float(np.mean(cn))
    L, ref = half_length(lag, c, c0)
    full = float(np.mean(c[lag > 0.6 * lag[-1]]) - c0) if len(lag) > 5 else np.nan
    # plain half-correlation lengths: vertical (mm) vs sideways (deg -> mm of arc)
    C0 = corr_matrix(F, colok, 0)
    _, cv0 = decay(C0, dz)
    Lz = float(lag[np.argmax(cv0 < 0.5)]) if (cv0 < 0.5).any() else float(lag[-1])
    Xs = np.where(np.isfinite(F), F, 0)[:, colok]; Xs = Xs - Xs.mean(1, keepdims=True)
    den = np.mean(np.sum(Xs * Xs, 1))
    lat = np.array([np.mean(np.sum(Xs * np.roll(Xs, k, 1), 1)) / den for k in range(0, int(30 / dcol))])
    Ls_deg = float(np.argmax(lat < 0.5) * dcol) if (lat < 0.5).any() else 30.0
    Rmed = float(np.nanmedian(R)) if R is not None else np.nan
    Ls_mm = Ls_deg * np.pi / 180 * Rmed
    X = cross_profile(C, dz)
    br = find_breaks(X, Z)
    secs = sector_breaks(F, colok, Z, dz)
    edges = [Z[0]] + br + [Z[-1]]
    bands = []
    for a, b in zip(edges[:-1], edges[1:]):
        rows = np.where((Z >= a) & (Z < b))[0]
        if len(rows) < 6:
            continue
        rad = float(np.nanmedian(R[rows])) if R is not None else np.nan
        wd, wm = stripe_widths(F, colok, rows, dcol, rad if np.isfinite(rad) else 0)
        bands.append(dict(z0=float(a), z1=float(b), length_mm=float(b - a), radius_mm=rad,
                          n_stripes=int(len(wd)),
                          width_deg_median=float(np.median(wd)) if len(wd) else None,
                          width_mm_median=float(np.median(wm)) if len(wm) and np.isfinite(rad) else None,
                          width_mm_iqr=[float(np.percentile(wm, 25)), float(np.percentile(wm, 75))] if len(wm) > 3 and np.isfinite(rad) else None))
    # width trend along height with fixed 8 mm windows (independent of breaks)
    trend = []
    win = max(6, int(8 / dz))
    for s0 in range(0, len(Z) - win + 1, win):
        rows = np.arange(s0, s0 + win)
        rad = float(np.nanmedian(R[rows])) if R is not None else np.nan
        wd, wm = stripe_widths(F, colok, rows, dcol, rad if np.isfinite(rad) else 0)
        if len(wd) >= 3:
            trend.append(dict(z=float(Z[rows].mean()), radius_mm=rad, width_deg=float(np.median(wd)),
                              width_mm=float(np.median(wm)) if np.isfinite(rad) else None, n=int(len(wd))))
    return dict(height_span_mm=float(Z[-1] - Z[0]), dz=dz,
                corr_short=float(ref + c0), corr_null=c0, excess_at_1mm=ref,
                L_half_mm=L, excess_far=full, Lz_half_mm=Lz, Ls_half_deg=Ls_deg, Ls_half_mm=Ls_mm,
                aspect=Lz / Ls_mm if Ls_mm and np.isfinite(Ls_mm) else None,
                decay=dict(lag_mm=lag[::max(1, len(lag) // 40)].tolist(),
                           c=c[::max(1, len(lag) // 40)].tolist()),
                breaks_z=br, sector_breaks_z=secs, bands=bands, width_trend=trend), C, X


def plot(name, Z, C, X, res, curv, out_png):
    import matplotlib; matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 4, figsize=(20, 5))
    ax[0].imshow(C, origin="lower", extent=[Z[0], Z[-1], Z[0], Z[-1]], vmin=0, vmax=max(0.3, np.percentile(C, 99)), cmap="viridis")
    ax[0].set(title=f"{name}: row-to-row similarity", xlabel="height mm", ylabel="height mm")
    for b in res["breaks_z"]:
        ax[0].axhline(b, color="r", lw=0.8); ax[0].axvline(b, color="r", lw=0.8)
    lag = np.array(res["decay"]["lag_mm"]); c = np.array(res["decay"]["c"])
    ax[1].plot(lag, c, label="vessel"); ax[1].axhline(res["corr_null"], color="k", ls="--", label="shuffled null")
    ax[1].axvline(res["L_half_mm"], color="r", ls=":", label=f"half length {res['L_half_mm']:.1f} mm")
    ax[1].set(title="similarity vs height separation", xlabel="separation mm"); ax[1].legend()
    ax[2].plot(Z, X); ax[2].axhline(0.5, color="r", ls=":")
    for k in curv:
        ax[2].axvline(k, color="g", ls="--", lw=0.8)
    for b in res["breaks_z"]:
        ax[2].axvline(b, color="r", lw=0.8)
    ax[2].set(title="continuity across each height (red=break, green=curve change)", xlabel="height mm", ylim=(0, 1.3))
    t = res["width_trend"]
    if t:
        zz = [x["z"] for x in t]
        ax[3].plot(zz, [x["width_deg"] for x in t], "o-", label="width deg")
        if t[0]["width_mm"] is not None:
            a2 = ax[3].twinx(); a2.plot(zz, [x["width_mm"] for x in t], "s--", color="C1", label="width mm"); a2.set_ylabel("mm of arc")
        ax[3].set(title="stripe width (FWHM) vs height", xlabel="height mm", ylabel="degrees")
    fig.tight_layout(); fig.savefig(out_png, dpi=80); plt.close(fig)


def main():
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("fields", nargs="+", help="*_field.npz")
    ap.add_argument("--meshdir", nargs="*", default=[], help="dirs to find NAME.stl for the radius profile")
    ap.add_argument("--out", default="results/strokes")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    allres = {}
    for f in a.fields:
        name = os.path.basename(f).replace("_field.npz", "")
        d = np.load(f); Z, E = d["Z"], d["E"].astype(float)
        R = None
        for md in a.meshdir:
            p = os.path.join(md, name + ".stl")
            if os.path.exists(p):
                try:
                    R = radius_profile(p, Z)
                except Exception as e:
                    print("radius fail", name, e)
                break
        res, C, X = analyse_field(Z, E, R)
        curv = curvature_peaks(Z, R) if R is not None else []
        res["curve_changes_z"] = curv
        res["name"] = name
        allres[name] = res
        plot(name, Z, C, X, res, curv, os.path.join(a.out, name + "_strokes.png"))
        with open(os.path.join(a.out, "strokes.json"), "w") as fh:
            json.dump(allres, fh, indent=1)
        print(name, f"L_half {res['L_half_mm']:.1f} mm of {res['height_span_mm']:.0f}; far excess {res['excess_far']:.3f}; breaks {[round(b,1) for b in res['breaks_z']]}; curves {[round(c,1) for c in curv]}", flush=True)
    with open(os.path.join(a.out, "strokes.json"), "w") as fh:
        json.dump(allres, fh, indent=1)


if __name__ == "__main__":
    main()
