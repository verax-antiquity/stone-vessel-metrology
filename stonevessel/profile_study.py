"""One command for the 'one pass or compound?' and 'one polish?' questions."""
import json
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .axis import find_axis, align_to_axis
from .analysis import feature_mask
from .sections import radial_samples
from .meridian import meridian, curvature, outer_profile
from .profile_models import compare_models, noise_floor, blend_depth
from .finish import corner_survey


def handle_angles(m, n_z=40):
    """Angles (deg) where lugs/handles sit, from horizontal slices."""
    H = m.bounds[1, 2]
    hits = np.zeros(360)
    for z in np.linspace(0.05 * H, 0.95 * H, n_z):
        r = radial_samples(m, z, 360)
        if r is None:
            continue
        bad = ~feature_mask(r)
        if 0.005 < bad.mean() < 0.5:
            hits += bad
    if hits.max() == 0:
        return []
    peaks = [i for i in range(360) if hits[i] > 0.5 * hits.max() and hits[i] >= hits[i - 1] and hits[i] >= hits[(i + 1) % 360]]
    merged = []
    for p in peaks:
        if not merged or p - merged[-1] > 20:
            merged.append(p)
    return merged


def body_range(m, angles):
    """Largest z-range where the outer skin is smooth and gentle: the 'body'."""
    H = m.bounds[1, 2]
    zs = np.arange(0, H, 0.25)
    Rmax = np.hypot(m.vertices[:, 0], m.vertices[:, 1]).max()
    kmax = np.zeros(len(zs))
    for phi in angles[:6]:
        r = outer_profile(m, np.radians(phi), zs)
        g = ~np.isnan(r)
        if g.sum() < 20:
            continue
        P = np.c_[np.interp(zs, zs[g], r[g]), zs]
        Q, s, k = curvature(P, 0.1, 1.0)
        kz = np.interp(zs, Q[:, 1], np.abs(k)) if np.all(np.diff(Q[:, 1]) > 0) else np.abs(np.interp(zs, np.sort(Q[:, 1]), k[np.argsort(Q[:, 1])]))
        kmax = np.maximum(kmax, kz)
    calm = kmax < max(3 * np.median(kmax[kmax > 0]), 1 / Rmax)
    best, cur = (0, 0), None
    for i, c in enumerate(calm):
        if c and cur is None:
            cur = i
        if (not c or i == len(calm) - 1) and cur is not None:
            if i - cur > best[1] - best[0]:
                best = (cur, i)
            cur = None
    return zs[best[0]] + 2, zs[best[1]] - 2


def study(mesh, outdir, name, n_meridians=24, max_arcs=5):
    os.makedirs(outdir, exist_ok=True)
    o, a = find_axis(mesh)
    m = align_to_axis(mesh, o, a)
    handles = handle_angles(m)
    angles = [p for p in np.arange(0, 360, 360 / n_meridians)
              if all(abs(((p - h + 180) % 360) - 180) >= 25 for h in handles)]
    z0, z1 = body_range(m, angles)

    zs = np.arange(z0, z1, 0.25)
    prof = []
    for phi in angles:
        r = outer_profile(m, np.radians(phi), zs)
        if np.isnan(r).mean() < 0.2:
            g = ~np.isnan(r)
            prof.append(np.interp(zs, zs[g], r[g]))
    prof = np.array(prof)
    pts = np.c_[np.median(prof, axis=0), zs]
    floor = noise_floor(pts)
    models, curves = compare_models(pts, max_arcs)

    # curvature steps between consecutive arcs of the best chain -> polishing needed
    best_chain = min((x for x in models if "chain" in x["model"]), key=lambda x: x["rms_um"] + 5 * x["params"])
    radii = best_chain["radii"]
    steps = [abs(1 / radii[i + 1] - 1 / radii[i]) for i in range(len(radii) - 1)]
    joins = [dict(delta_kappa=d, blend_10mm_um=blend_depth(d, 10) * 1000, blend_20mm_um=blend_depth(d, 20) * 1000)
             for d in steps]

    corners, raw = corner_survey(m, angles, skip=handles)

    summary = dict(name=name, height_mm=float(m.bounds[1, 2]), handle_angles_deg=handles,
                   meridians_used=len(prof), body_z_range_mm=[float(z0), float(z1)],
                   noise_floor_um=floor * 1000, models=models, best_compound=best_chain,
                   joins=joins, corners=corners)
    with open(os.path.join(outdir, f"{name}_profile.json"), "w") as f:
        json.dump(summary, f, indent=2, default=float)

    fig, ax = plt.subplots(2, 2, figsize=(14, 11))
    a0 = ax[0, 0]
    for phi in angles[::2]:
        P = meridian(m, np.radians(phi))
        a0.plot(P[:, 0], P[:, 1], lw=.4, color="0.5")
    for c in corners:
        col = "tab:red" if c["kind"] == "convex edge" else "tab:blue"
        a0.plot(c["rho"], c["z"], "o", color=col, ms=5)
        a0.annotate(f"r={c['radius_mm']:.2f}", (c["rho"], c["z"]), fontsize=7, xytext=(4, 0), textcoords="offset points")
    a0.axhspan(z0, z1, color="y", alpha=.15, label="body used for fits")
    a0.set(aspect="equal", xlabel="radius (mm)", ylabel="height (mm)", title="Outlines; red=convex edge, blue=concave join")
    a0.legend(fontsize=8)

    a1 = ax[0, 1]
    for phi in angles:
        P = meridian(m, np.radians(phi))
        if P[0, 1] > P[-1, 1]:
            P = P[::-1]
        Q, s, k = curvature(P, 0.1, 2.0)
        sel = (Q[:, 1] > z0) & (Q[:, 1] < z1)
        a1.plot(Q[sel, 1], 1000 * k[sel], lw=.5, color="0.4")
    zc = np.cumsum([0] + best_chain["lengths"])
    for i, R in enumerate(radii):
        a1.hlines(1000 / R, z0 + zc[i], z0 + zc[i + 1], color="tab:red", lw=2)
    a1.set(xlabel="height (mm), approx. arc length for chain", ylabel="curvature (1/m)",
           title=f"Body curvature, all angles; red = best {len(radii)}-arc compound")

    a2 = ax[1, 0]
    names = [x["model"] for x in models]
    a2.barh(names, [x["rms_um"] for x in models], color="tab:gray")
    a2.axvline(floor * 1000, color="tab:green", ls="--", label=f"noise floor {floor*1000:.0f} um")
    a2.set(xlabel="RMS distance from scan (um)", title="One-pass vs compound fits of the body")
    a2.legend()

    a3 = ax[1, 1]; a3.axis("off")
    rows = [[f"{c['z']:.1f}", f"{c['rho']:.1f}", c["kind"], f"{c['turn_deg']:.0f}",
             f"{c['radius_mm']:.2f} +/- {c['radius_sd']:.2f}", f"{c['apex_depth_mm']*1000:.0f}", c["n_angles"]]
            for c in corners]
    if rows:
        t = a3.table(cellText=rows, colLabels=["z", "rho", "kind", "turn deg", "radius mm", "apex depth um", "n"],
                     loc="upper center")
        t.auto_set_font_size(False); t.set_fontsize(8); t.scale(1, 1.3)
    a3.set_title("Corners (consistent all round the jar)")
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, f"{name}_profile.png"), dpi=110)
    plt.close(fig)
    return summary
