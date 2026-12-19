"""Facet search in the zones the lugs shelter.

If the body was milled in vertical passes and then tumbled, facet edges survive
longest where the abrasive could not reach: tight against the lugs, and just
above/below them. A vertical pass leaves its edge at the SAME angle at every
height, so we stack many slices:

  e(theta, z) = r(theta, z) - smooth fit of that slice (low harmonics)
  kappa(theta, z) = cross-section curvature of the slice outline

Averaging e and kappa over z keeps vertical edges and cancels random texture.
Each window next to a lug is compared with control windows on open wall
(90 deg away) over the same heights.
"""
import numpy as np

from .axis import find_axis, align_to_axis
from .sections import radial_samples
from .analysis import feature_mask


def _smooth_fit(r, mask, order):
    n = len(r); th = 2 * np.pi * np.arange(n) / n
    A = [np.ones(n)]
    for k in range(1, order + 1):
        A += [np.cos(k * th), np.sin(k * th)]
    A = np.array(A).T
    c, *_ = np.linalg.lstsq(A[mask], r[mask], rcond=None)
    return A @ c


def lug_field(m, n_theta=2880, dz=0.25, keep_order=12):
    """Residual map e(theta, z) and lug mask over the whole height."""
    H = m.bounds[1, 2]
    zs = np.arange(0.03 * H, 0.97 * H, dz)
    E, M, Z = [], [], []
    for z in zs:
        r = radial_samples(m, z, n_theta)
        if r is None:
            continue
        mask = feature_mask(r)
        if mask.mean() < 0.4:
            continue
        E.append(np.where(mask, r - _smooth_fit(r, mask, keep_order), np.nan))
        M.append(~mask); Z.append(z)
    return np.array(Z), np.array(E), np.array(M)


def _edge_signal(e, dth):
    """Curvature-like 2nd difference of the residual: flats->0, facet edges->spikes."""
    return -(np.roll(e, -1, axis=1) - 2 * e + np.roll(e, 1, axis=1)) / dth ** 2


def _window_stats(Z, E, cols, rows):
    sub = E[np.ix_(rows, cols)]
    good = np.isfinite(sub).mean(0) > 0.6
    if good.sum() < 10 or len(rows) < 8:
        return None
    sub = sub[:, good]
    # vertical-stack: mean over height vs per-slice spread
    stack = np.nanmean(sub, axis=0)
    rough = np.nanstd(sub)
    # vertical coherence: how much of each slice's pattern is the shared stack
    coh = np.nanmean([np.corrcoef(np.nan_to_num(row - np.nanmean(row)), stack - stack.mean())[0, 1]
                      for row in sub if np.isfinite(row).mean() > 0.8])
    # periodicity of the stacked profile
    s = stack - stack.mean()
    ac = np.correlate(s, s, "full")[len(s) - 1:]
    ac /= ac[0] + 1e-30
    # first autocorrelation peak after the first zero crossing
    zc = np.argmax(ac < 0) if (ac < 0).any() else len(ac)
    pk = zc + int(np.argmax(ac[zc:len(ac) // 2])) if zc < len(ac) // 2 else 0
    return dict(rows=len(rows), stack_rms_um=float(np.sqrt(np.mean(s ** 2)) * 1000),
                rough_um=float(rough * 1000), coherence=float(coh), period_cols=int(pk),
                period_peak=float(ac[pk]) if pk else 0.0, stack=s)


def find_lugs(Z, M, theta, min_cols_deg=4):
    """Lugs = connected angular runs of the feature mask, each with its z-range."""
    n = M.shape[1]
    frac = M.mean(0)
    on = frac > 0.02
    lugs, i = [], 0
    # start scanning at an 'off' column so runs do not wrap
    start = int(np.argmin(frac))
    order = (np.arange(n) + start) % n
    run = []
    for c in list(order) + [order[0]]:
        if on[c]:
            run.append(c)
        elif run:
            if len(run) * 360 / n >= min_cols_deg:
                rows = np.where(M[:, run].mean(1) > 0.2)[0]
                if len(rows) >= 4:
                    lugs.append(dict(cols=np.array(run), rows=rows))
            run = []
    return lugs


def lug_zone_study(m, lug_angles=None, n_theta=2880, half_width_deg=25, ctrl_offset_deg=90, margin_deg=3.0, margin_mm=1.5):
    Z, E, M = lug_field(m, n_theta)
    th = np.arange(n_theta) * 360 / n_theta
    dcol = 360 / n_theta
    out = []
    for lug in find_lugs(Z, M, th):
        c, rws = lug["cols"], lug["rows"]
        z0, z1 = Z[rws].min(), Z[rws].max()
        hb = max(0.6 * (z1 - z0), 5.0)
        w = int(half_width_deg / dcol)
        mg = int(margin_deg / dcol)   # stay clear of the lug's own blend into the wall
        left = (c[0] - mg - np.arange(w))[::-1] % n_theta
        right = (c[-1] + mg + np.arange(w)) % n_theta
        rows_band = np.where((Z >= z0) & (Z <= z1))[0]
        rows_above = np.where((Z > z1 + margin_mm) & (Z <= z1 + margin_mm + hb))[0]
        rows_below = np.where((Z < z0 - margin_mm) & (Z >= z0 - margin_mm - hb))[0]
        zones = {
            "beside lug (left)": (left, rows_band),
            "beside lug (right)": (right, rows_band),
            "above lug": (c, rows_above),
            "below lug": (c, rows_below),
        }
        off = int(ctrl_offset_deg / dcol)
        for name, (cc, r) in list(zones.items()):
            zones["control " + name] = ((cc + off) % n_theta, r)
        res = {}
        for name, (cc, r) in zones.items():
            st = _window_stats(Z, E, cc, r)
            if st:
                st["deg_per_col"] = dcol
                res[name] = st
        centre = float(np.degrees(np.angle(np.exp(1j * np.radians(th[c])).mean())) % 360)
        out.append(dict(lug_deg=centre, z_range=[float(z0), float(z1)], zones=res))
    return dict(Z=Z, E=E, M=M, theta=th, lugs=out)


def anisotropy(Z, E, radius_mm, max_lag_mm=6.0):
    """Direction of the fine surface marks on open wall.

    Correlation length of the residual along the height (Lz) and around the
    circumference (Ls, in mm of arc). Turning leaves rings: Ls >> Lz.
    Vertical strokes (milling, up-down grinding) leave streaks: Lz >> Ls.
    """
    F = np.where(np.isfinite(E), E, np.nan)
    F = F - np.nanmean(F)
    dz = np.median(np.diff(Z))
    ds = 2 * np.pi * radius_mm / F.shape[1]

    def corr_len(axis, step):
        lags = np.arange(1, int(max_lag_mm / step))
        r0 = np.nanmean(F * F)
        prev = 1.0
        for L in lags:
            if axis == 0:
                c = np.nanmean(F[L:] * F[:-L]) / r0
            else:
                c = np.nanmean(F * np.roll(F, L, axis=1)) / r0
            if c < np.exp(-1):
                # linear interpolate the 1/e crossing
                return float((L - 1 + (prev - np.exp(-1)) / max(prev - c, 1e-9)) * step)
            prev = c
        return float(max_lag_mm)

    Lz, Ls = corr_len(0, dz), corr_len(1, ds)
    return dict(Lz_mm=Lz, Ls_mm=Ls, ratio=Lz / max(Ls, 1e-9))


def vertical_strokes(Z, E, radius_mm, z_frac=(0.10, 0.85), smooth_deg=0.5, prom_sigma=0.7):
    """Test for vertical passes with IRREGULAR rotation steps.

    A regular index shows up in the Fourier test; a hand-set index does not.
    What survives either way: each pass leaves a mark that is the same at every
    height. So:
      V      = share of the residual variance that is the height-average
               (1/N_rows for random texture, ~0 for turned rings, high for
               vertical passes)
      V_null = the same for a shuffled control (each row rotated at random),
               the level expected by chance
      stripes: peaks of the height-averaged residual; spacing between them in
               degrees and mm of arc (spacing = rotation step / tool width).
    """
    n = E.shape[1]
    lo, hi = np.quantile(Z, z_frac)
    rows = (Z >= lo) & (Z <= hi)
    F = E[rows]
    cols = np.isfinite(F).all(0)
    F = F[:, cols]
    if F.shape[0] < 10 or F.shape[1] < n * 0.3:
        return None
    med = np.median(F); mad = np.median(np.abs(F - med)) * 1.4826 + 1e-12
    F = np.clip(F, med - 4 * mad, med + 4 * mad)
    F = F - F.mean(1, keepdims=True)
    stack = F.mean(0)
    V = float(np.var(stack) / np.mean(np.var(F, axis=1)))
    rng = np.random.default_rng(0)
    nulls = []
    for _ in range(20):
        G = np.array([np.roll(r, rng.integers(len(r))) for r in F])
        nulls.append(np.var(G.mean(0)) / np.mean(np.var(G, axis=1)))
    Vn = float(np.mean(nulls)); Vn_sd = float(np.std(nulls))
    # stripes on the full circle (cols kept in order; gaps where lugs were)
    dcol = 360 / n
    k = max(int(smooth_deg / dcol), 1)
    g = np.exp(-0.5 * (np.arange(-3 * k, 3 * k + 1) / k) ** 2); g /= g.sum()
    s = np.convolve(stack, g, "same")
    sd = s.std()
    peaks = [i for i in range(1, len(s) - 1) if s[i] > s[i - 1] and s[i] >= s[i + 1] and s[i] > prom_sigma * sd]
    th = np.where(cols)[0][peaks] * dcol
    sp = np.diff(th)
    sp = sp[sp < 20]                       # ignore jumps over lug gaps
    return dict(V=V, V_null=Vn, V_null_sd=Vn_sd, V_sigma=float((V - Vn) / (Vn_sd + 1e-12)),
                stack_rms_um=float(stack.std() * 1000), n_stripes=len(peaks),
                spacing_deg_median=float(np.median(sp)) if len(sp) else None,
                spacing_deg_iqr=[float(np.percentile(sp, 25)), float(np.percentile(sp, 75))] if len(sp) else None,
                spacing_mm_median=float(np.median(sp) * np.pi / 180 * radius_mm) if len(sp) else None,
                spacing_cv=float(sp.std() / sp.mean()) if len(sp) > 2 else None,
                rows=int(F.shape[0]), z_band=[float(lo), float(hi)])
