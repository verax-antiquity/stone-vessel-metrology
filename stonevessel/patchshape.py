"""Cross-section shape of the tool patches: V (chisel), scoop, or flat-bottomed?

On the residual map F[z, theta] (radius minus smooth fit, high-passed), material
removed by a tool shows as hollows (negative). For every clear hollow and every
clear ridge we take the sideways profile through it and fit

    depth(x) = a + b * |x / w| ** p

over its central part. p ~ 1: straight-sided V (chisel / pointed tool);
p ~ 2: rounded (scoop, ball, abrasive pad); p > 3: flat bottom (broad flat tool).

The pairing matters more than either alone:
  overlapping scoops -> rounded hollows (p~2) with SHARP ridges (p<1.5) between
  V cuts / facets    -> sharp hollows (p~1) and sharp ridges (p~1)
  random texture     -> hollows and ridges alike (same p)
We report the median p for hollows and ridges, and the hollow/ridge asymmetry,
plus the same along the height (vertical profile through each hollow): a tool
dragged up/down and lifted makes hollows with flat floors and tapered ends.
"""
import numpy as np


def _fit_p(prof, x):
    """Best p on a grid for prof ~ a + b|x|^p (prof normalised: min at x=0)."""
    best = (np.inf, np.nan)
    X = np.abs(x)
    for p in np.arange(0.5, 6.01, 0.1):
        A = np.c_[np.ones_like(X), X ** p]
        c, res, *_ = np.linalg.lstsq(A, prof, rcond=None)
        r = np.sum((A @ c - prof) ** 2)
        if c[1] > 0 and r < best[0]:
            best = (r, p)
    return best[1]


def _halfwidth(row, i, level):
    """Columns left/right of i where row climbs back above level."""
    n = len(row)
    l = i
    while l > 0 and np.isfinite(row[l]) and row[l] < level:
        l -= 1
    r = i
    while r < n - 1 and np.isfinite(row[r]) and row[r] < level:
        r += 1
    if not (np.isfinite(row[l]) and np.isfinite(row[r])):
        return None
    return l, r


def features(F, sign=-1, min_sigma=1.0, z_smooth=2, max_n=4000, rng=None):
    """Find hollows (sign=-1) or ridges (+1); return their sideways and vertical p."""
    rng = rng or np.random.default_rng(0)
    G = F.copy() if sign == -1 else -F.copy()   # features are minima of G
    # light vertical smoothing to suppress scan noise
    if z_smooth > 1:
        k = np.ones(z_smooth) / z_smooth
        G = np.apply_along_axis(lambda c: np.convolve(np.nan_to_num(c), k, "same"), 0, G)
        G[~np.isfinite(F)] = np.nan
    sd = np.nanstd(G)
    nz, nt = G.shape
    cand = []
    for zi in range(2, nz - 2):
        row = G[zi]
        for ti in range(2, nt - 2):
            v = row[ti]
            if not np.isfinite(v) or v > -min_sigma * sd:
                continue
            if v <= row[ti - 1] and v <= row[ti + 1] and v <= G[zi - 1, ti] and v <= G[zi + 1, ti]:
                cand.append((zi, ti))
    if len(cand) > max_n:
        cand = [cand[i] for i in rng.choice(len(cand), max_n, replace=False)]
    ps, pz, widths, lengths, asym = [], [], [], [], []
    for zi, ti in cand:
        row = G[zi]
        hw = _halfwidth(row, ti, row[ti] * 0.0)       # back up to the mean level
        if hw is None:
            continue
        l, r = hw
        w = r - l
        if w < 4 or w > nt // 8:
            continue
        seg = row[l:r + 1]
        x = (np.arange(l, r + 1) - ti) / (w / 2)
        keep = np.abs(x) <= 0.8
        if keep.sum() < 5:
            continue
        prof = seg[keep] - row[ti]
        ps.append(_fit_p(prof, x[keep]))
        widths.append(w)
        asym.append((ti - l) / max(w, 1))
        col = G[:, ti]
        hv = _halfwidth(col, zi, col[zi] * 0.0)
        if hv is not None and hv[1] - hv[0] >= 4:
            a, b = hv
            xz = (np.arange(a, b + 1) - zi) / ((b - a) / 2)
            kz = np.abs(xz) <= 0.8
            if kz.sum() >= 5:
                pz.append(_fit_p(col[a:b + 1][kz] - col[zi], xz[kz]))
                lengths.append(b - a)
    ps, pz = np.array(ps), np.array(pz)
    return dict(n=int(len(ps)),
                p_side_median=float(np.nanmedian(ps)) if len(ps) else None,
                p_side_iqr=[float(np.nanpercentile(ps, 25)), float(np.nanpercentile(ps, 75))] if len(ps) else None,
                frac_V=float(np.mean(ps < 1.4)) if len(ps) else None,
                frac_round=float(np.mean((ps >= 1.6) & (ps <= 2.6))) if len(ps) else None,
                frac_flat=float(np.mean(ps > 3.0)) if len(ps) else None,
                p_vert_median=float(np.nanmedian(pz)) if len(pz) else None,
                width_cols_median=float(np.median(widths)) if widths else None,
                length_rows_median=float(np.median(lengths)) if lengths else None,
                asym_median=float(np.median(asym)) if asym else None,
                asym_iqr=[float(np.percentile(asym, 25)), float(np.percentile(asym, 75))] if asym else None)


def analyse(F):
    h = features(F, -1)
    r = features(F, +1)
    out = dict(hollows=h, ridges=r)
    if h["p_side_median"] and r["p_side_median"]:
        out["hollow_minus_ridge_p"] = h["p_side_median"] - r["p_side_median"]
    return out
