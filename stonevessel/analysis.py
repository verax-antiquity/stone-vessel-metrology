"""Shape analysis aimed at one question: what kind of machine made this surface?

Lathe (continuous rotation)  -> cross-sections are circles; leftover error has
                                no preferred harmonic and no phase that stays
                                fixed with height.
Indexed vertical milling     -> each slice is N tool passes joined together, so
(N stops of a rotary table)     r(theta) has energy at harmonic N (and 2N, 3N...)
                                and that pattern has the SAME phase at every
                                height, because the passes run top to bottom.
Tumbling/abrasive polishing  -> removes high harmonics first; the spectrum rolls
                                off and sharp edges become radiused.

The profile r(z) is also broken into circular arcs: a pivoted arm (compass,
swinging template, lever) draws arcs, so few arcs = a simple mechanism.
"""
import numpy as np

from .axis import find_axis, align_to_axis
from .sections import radial_samples, fit_circle


def harmonic_fit(r, mask, max_order):
    """Fourier coefficients of r(theta) for orders 1..max_order.

    Masked samples (handles) are bridged by periodic linear interpolation first,
    which keeps the fit stable; it slightly blurs orders whose period is shorter
    than the gaps, so handle-heavy slices are down-weighted later.
    """
    n = len(r)
    t = np.arange(n)
    rr = np.interp(t, t[mask], r[mask], period=n) if not mask.all() else r
    F = np.fft.rfft(rr) / n
    return float(F[0].real), 2 * np.conj(F[1:max_order + 1])   # a_k + i b_k


def feature_mask(r, k=6.0):
    """True where r(theta) looks like plain wall, False on handles/lugs/spouts."""
    med = np.median(r)
    mad = np.median(np.abs(r - med)) + 1e-12
    wall = np.abs(r - med) < max(k * 1.4826 * mad, 0.002 * med)
    # widen excluded zones a little
    bad = ~wall
    w = max(len(r) // 180, 1)
    bad = np.convolve(bad, np.ones(2 * w + 1), mode="same") > 0
    return ~bad


def fit_arcs(r, z, tol):
    """Greedy split of the profile (r(z)) into circular arcs within `tol`.

    Returns list of dicts: z range, arc radius, centre (r, z). A straight run
    is reported with radius = inf.
    """
    pts = np.c_[r, z]
    arcs, i, n = [], 0, len(pts)
    while i < n - 2:
        j, best = i + 2, None
        while j <= n:
            seg = pts[i:j]
            cx, cy, R, rms = fit_circle(seg)
            err = np.abs(np.hypot(seg[:, 0] - cx, seg[:, 1] - cy) - R).max()
            if err > tol and j - i > 3:
                break
            best = (j, cx, cy, R)
            j += 1
        j, cx, cy, R = best
        arcs.append(dict(z0=float(z[i]), z1=float(z[j - 1]), radius=float(R) if R < 1e4 * np.ptp(z) else float("inf"),
                         centre_r=float(cx), centre_z=float(cy)))
        i = j - 1
    return arcs


def analyse(mesh, n_slices=80, n_theta=1440, max_order=90, trim=0.04, arc_tol=None):
    origin, axis = find_axis(mesh)
    m = align_to_axis(mesh, origin, axis)
    H = m.bounds[1, 2]
    zs = np.linspace(trim * H, (1 - trim) * H, n_slices)
    rows = []
    for z in zs:
        r = radial_samples(m, z, n_theta)
        if r is None:
            continue
        mask = feature_mask(r)
        if mask.mean() < 0.5:
            continue
        a0, c = harmonic_fit(r, mask, max_order)
        # out-of-round about the slice's OWN best circle: order 1 (= the slice
        # centre being off the axis) is excluded and reported separately
        rows.append(dict(z=z, r_mean=a0, c=c, feature_frac=1 - mask.mean(),
                         rms_roundness=float(np.sqrt(np.sum(np.abs(c[1:]) ** 2) / 2)), r=r, mask=mask))
    Z = np.array([w["z"] for w in rows])
    R = np.array([w["r_mean"] for w in rows])
    C = np.array([w["c"] for w in rows])                 # slices x orders
    amp = np.abs(C)
    ff = np.array([w['feature_frac'] for w in rows])
    clean = ff < 0.005
    # handle slices carry gap-interpolation artefacts: use clean slices when we have enough
    wts = (clean if clean.sum() >= 10 else (1 - ff) ** 2).astype(float)[:, None]
    orders = np.arange(1, max_order + 1)

    # phase coherence along height for each order (1 = passes line up perfectly)
    unit = C / (amp + 1e-15)
    coherence = np.abs((C * wts).sum(0)) / ((amp * wts).sum(0) + 1e-15)
    mean_amp = (amp * wts).sum(0) / wts.sum()

    # prominence: order n vs its neighbourhood. The +-2 neighbours are tested
    # separately because 2-fold features (a pair of handles, ovality) put energy
    # on every even order and would otherwise fake an "indexing" peak.
    L = len(orders)
    prom = np.zeros(L); side = np.zeros(L)
    for i in range(L):
        nb = [j for j in range(max(0, i - 4), min(L, i + 5)) if j != i]
        prom[i] = mean_amp[i] / (np.median(mean_amp[nb]) + 1e-15)
        s2 = [mean_amp[j] for j in (i - 2, i + 2) if 0 <= j < L]
        side[i] = mean_amp[i] / (max(s2) + 1e-15)
    passes = (prom > 6) & (side > 3) & (coherence > 0.8) & (orders >= 3)
    score = prom * coherence * np.minimum(side, 10)
    order_by = [int(orders[i]) for i in np.argsort(-score) if orders[i] >= 3]
    cand = order_by[:5]
    indexed = bool(passes.any())
    if indexed:
        top = int(orders[np.argmax(np.where(passes, score, -1))])
        # report the fundamental: smallest passing divisor of the top order
        fund = min([d for d in range(3, top + 1) if top % d == 0 and passes[d - 1]] or [top])
        cand = [fund] + [c for c in cand if c != fund][:4]
    b = cand[0] - 1
    harmonics = [k * cand[0] for k in range(1, 6) if k * cand[0] <= max_order and passes[k * cand[0] - 1]]
    verdict = (f"INDEXED-LIKE: {cand[0]}-fold pattern, phase-locked over height "
               f"(prominence {prom[b]:.1f}, coherence {coherence[b]:.2f}, {mean_amp[b]*1000:.1f} um; "
               f"harmonics seen {harmonics})"
               if indexed else
               f"LATHE-LIKE / no indexing signature above noise (best {cand[0]}-fold, prominence {prom[b]:.1f}, "
               f"coherence {coherence[b]:.2f})")

    arc_tol = arc_tol or 0.002 * R.max()
    arcs = fit_arcs(R, Z, arc_tol)

    # axis straightness: slice centres (order-1 term) vs a straight line
    cen = np.c_[C[:, 0].real, C[:, 0].imag]
    good = np.array([w["feature_frac"] < 0.005 for w in rows])
    if good.sum() < 5:
        good[:] = True
    Afit = np.c_[Z[good], np.ones(good.sum())]
    wander = []
    for j in range(2):
        coef, *_ = np.linalg.lstsq(Afit, cen[good, j], rcond=None)
        wander.append(cen[:, j] - np.c_[Z, np.ones(len(Z))] @ coef)
    wander = np.hypot(*wander)
    hi = orders >= 10
    rolloff = float(np.polyfit(np.log(orders[hi]), np.log(mean_amp[hi] + 1e-15), 1)[0])
    handles = [dict(z=float(w["z"]), frac=float(w["feature_frac"])) for w in rows if w["feature_frac"] > 0.01]

    return dict(
        height=float(H), max_radius=float(R.max()), axis=axis.tolist(), origin=np.asarray(origin).tolist(),
        z=Z, r=R, orders=orders, mean_amp=mean_amp, coherence=coherence, score=score,
        indexing_candidates=cand, verdict=verdict, indexed=indexed,
        best_index=dict(order=cand[0], prominence=float(prom[cand[0] - 1]), coherence=float(coherence[cand[0] - 1]),
                        amplitude=float(mean_amp[cand[0] - 1])),
        roundness_rms=np.array([w["rms_roundness"] for w in rows]),
        ovality=amp[:, 1].tolist(), decentre=amp[:, 0].tolist(), axis_wander=wander.tolist(),
        axis_wander_rms=float(np.sqrt(np.mean(wander[good] ** 2))),
        spectrum_rolloff=rolloff,
        profile_arcs=arcs, arc_tol=float(arc_tol),
        feature_slices=handles,
        slices=rows, aligned=m,
    )
