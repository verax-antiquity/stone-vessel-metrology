"""Was the squared neck inset cut in the same set-up as the body, or added later?

Hypothesis (user): tool marks at the neck could not be polished out, so a
square-section lathe bit was run round the neck afterwards as a quick fix.

If the inset was cut AFTER the body (re-mounted, after tumbling) we expect:
  1. its circle centre is off the body's axis (re-centring error) and/or tilted
  2. different roundness from the body (a different machine/set-up)
  3. different surface texture: crisp turned surface vs tumbled body, so
     fine-scale roughness differs
  4. sharp edges: inset corners not rounded by the tumble, while the
     body/rim edges are
If it was cut with the body and tumbled with it, all four match.

Measurements come from horizontal slices (centre, roundness, texture by
harmonic band) and the corner survey (edge radii).
"""
import numpy as np

from .sections import radial_samples
from .analysis import feature_mask, harmonic_fit
from .meridian import outer_profile, curvature


def find_insets(m, angles, top_frac=0.4, min_turn_deg=35):
    """Find the shoulder-to-collar corner and the collar above it.

    Uses the median outer profile r(z) over the top of the vessel. The corner
    is where the wall direction changes most abruptly (over ~2 mm). Returns a
    list with one (z_lo, z_hi) collar band, or [] if no sharp corner or the
    scan stops too soon above it.
    """
    H = m.bounds[1, 2]
    zs = np.arange((1 - top_frac) * H, H, 0.1)
    prof = []
    for phi in angles:
        r = outer_profile(m, np.radians(phi), zs)
        if np.isfinite(r).mean() > 0.7:
            g = np.isfinite(r)
            prof.append(np.interp(zs, zs[g], r[g]))
    if len(prof) < 3:
        return [], zs, None
    r = np.median(prof, axis=0)
    k = np.exp(-0.5 * (np.arange(-10, 11) / 4.0) ** 2); k /= k.sum()
    rs = np.convolve(np.pad(r, 10, mode="edge"), k, "valid")
    alpha = np.degrees(np.arctan(np.gradient(rs, zs)))     # wall angle from vertical
    w = 10                                                  # 1 mm either side
    turn = np.zeros_like(alpha)
    turn[w:-w] = alpha[2 * w:] - alpha[:-2 * w]
    # a shoulder (r falling with z, alpha < 0) turning up into a collar: alpha increases
    i = int(np.argmax(turn))
    if turn[i] < min_turn_deg:
        return [], zs, r
    zc = zs[i]
    above = (zs > zc + 1.0) & (np.abs(alpha) < 30)
    if above.sum() < 15:
        return [], zs, r
    # first contiguous near-vertical run above the corner = collar face
    idx = np.where(above)[0]
    run_end = idx[0]
    while run_end + 1 < len(zs) and above[run_end + 1]:
        run_end += 1
    z_hi = zs[run_end]
    if z_hi - zs[idx[0]] < 1.5:
        return [], zs, r
    return [(float(zs[idx[0]]), float(z_hi), float(zc), float(turn[i]))], zs, r


def band_stats(m, z_lo, z_hi, n_theta=1440, dz=0.25, max_order=180):
    rows = []
    for z in np.arange(z_lo, z_hi, dz):
        r = radial_samples(m, z, n_theta)
        if r is None:
            continue
        mask = feature_mask(r)
        if mask.mean() < 0.7:
            continue
        a0, c = harmonic_fit(r, mask, max_order)
        rows.append(dict(z=z, r=a0, cen=c[0], c=c))
    if len(rows) < 3:
        return None
    C = np.array([w["c"] for w in rows])
    amp2 = np.abs(C) ** 2 / 2
    return dict(z=np.array([w["z"] for w in rows]), r=np.array([w["r"] for w in rows]),
                cen=np.array([[w["cen"].real, w["cen"].imag] for w in rows]),
                round_um=float(np.median(np.sqrt(amp2[:, 1:].sum(1))) * 1000),
                low_um=float(np.median(np.sqrt(amp2[:, 1:15].sum(1))) * 1000),
                mid_um=float(np.median(np.sqrt(amp2[:, 15:60].sum(1))) * 1000),
                fine_um=float(np.median(np.sqrt(amp2[:, 60:].sum(1))) * 1000))


def compare(m, inset, body_len=20.0):
    """Collar band vs the shoulder/body directly below the corner (same scan)."""
    z0, z1, zc, turn = inset
    pad = 0.3
    ins = band_stats(m, z0, z1 - pad)
    body = band_stats(m, max(zc - 1.5 - body_len, m.bounds[0, 2] + 1), zc - 1.5)
    if ins is None or body is None:
        return None
    # body axis line (x(z), y(z)) extrapolated into the inset
    A = np.c_[body["z"], np.ones(len(body["z"]))]
    pred = []
    for j in range(2):
        coef, *_ = np.linalg.lstsq(A, body["cen"][:, j], rcond=None)
        pred.append(np.c_[ins["z"], np.ones(len(ins["z"]))] @ coef)
        if j == 0:
            bx = coef
        else:
            by = coef
    off = np.hypot(ins["cen"][:, 0] - pred[0], ins["cen"][:, 1] - pred[1])
    body_res = np.hypot(body["cen"][:, 0] - A @ bx, body["cen"][:, 1] - A @ by)
    return dict(inset_z=[float(z0), float(z1)], corner_z=zc, corner_turn_deg=turn,
                centre_offset_um=float(np.median(off) * 1000),
                body_centre_scatter_um=float(np.sqrt(np.mean(body_res ** 2)) * 1000),
                inset=dict((k, v) for k, v in ins.items() if k.endswith("_um")),
                body=dict((k, v) for k, v in body.items() if k.endswith("_um")),
                inset_r_mm=float(np.median(ins["r"])), body_r_mm=float(np.median(body["r"])))
