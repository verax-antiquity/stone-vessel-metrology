"""Write plots + JSON summary for one analysed vessel."""
import json
import os

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt


def summary(A):
    keys = ["height", "max_radius", "axis", "origin", "verdict", "indexed", "indexing_candidates",
            "best_index", "spectrum_rolloff", "arc_tol", "profile_arcs", "feature_slices"]
    out = {k: A[k] for k in keys}
    out["roundness_rms_median_mm"] = float(np.median(A["roundness_rms"]))
    out["axis_wander_rms_mm"] = A["axis_wander_rms"]
    out["n_profile_arcs"] = len(A["profile_arcs"])
    return out


def write_report(A, outdir, name="vessel"):
    os.makedirs(outdir, exist_ok=True)
    with open(os.path.join(outdir, f"{name}_summary.json"), "w") as f:
        json.dump(summary(A), f, indent=2, default=float)

    fig, ax = plt.subplots(2, 2, figsize=(13, 10))
    # 1. profile with arcs
    a = ax[0, 0]
    a.plot(A["r"], A["z"], "k.", ms=3, label="mean radius per slice")
    for arc in A["profile_arcs"]:
        if np.isfinite(arc["radius"]):
            zz = np.linspace(arc["z0"], arc["z1"], 50)
            rr = arc["centre_r"] + np.sign(np.interp(zz.mean(), A["z"], A["r"]) - arc["centre_r"]) * \
                np.sqrt(np.maximum(arc["radius"] ** 2 - (zz - arc["centre_z"]) ** 2, 0))
            a.plot(rr, zz, lw=2, alpha=.7)
    a.set(xlabel="radius (mm)", ylabel="height (mm)", aspect="equal",
          title=f"Profile: {len(A['profile_arcs'])} circular arcs within {A['arc_tol']*1000:.0f} um")
    # 2. spectrum
    a = ax[0, 1]
    a.semilogy(A["orders"], A["mean_amp"] * 1000, "k-", lw=1, label="mean amplitude (um)")
    sc = a.scatter(A["orders"], A["mean_amp"] * 1000, c=A["coherence"], cmap="viridis", vmin=0, vmax=1, s=14)
    plt.colorbar(sc, ax=a, label="phase coherence over height")
    a.set(xlabel="harmonic order (lobes per revolution)", ylabel="amplitude (um)", title=A["verdict"][:70])
    # 3. deviation map
    a = ax[1, 0]
    D = np.array([(w["r"] - w["r_mean"]) * 1000 for w in A["slices"]])
    lim = np.percentile(np.abs(D), 98)
    im = a.imshow(D, aspect="auto", origin="lower", cmap="RdBu_r", vmin=-lim, vmax=lim,
                  extent=[0, 360, A["z"][0], A["z"][-1]])
    plt.colorbar(im, ax=a, label="deviation from slice mean (um)")
    a.set(xlabel="angle (deg)", ylabel="height (mm)",
          title="Unrolled surface: vertical stripes = indexed passes")
    # 4. roundness
    a = ax[1, 1]
    a.plot(A["z"], A["roundness_rms"] * 1000, "k-", label="RMS out-of-round (wall only)")
    a.plot(A["z"], np.array(A["ovality"]) * 1000, "r-", label="2-lobe (ovality) amplitude")
    a.plot(A["z"], np.array(A["axis_wander"]) * 1000, "b--", label="slice centre off straight axis")
    a.set(xlabel="height (mm)", ylabel="um", title="Roundness (about each slice's own circle) and axis wander"); a.legend()
    fig.tight_layout()
    fig.savefig(os.path.join(outdir, f"{name}_report.png"), dpi=110)
    plt.close(fig)
