"""Run the lug-zone facet search and the neck-inset check on one or more scans.

    python -m stonevessel.protected scans/*.stl --out results/protected
"""
import json
import os
import sys

import numpy as np
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt

from .io import load_mesh
from .batch import guess_scale
from .axis import find_axis, align_to_axis
from .profile_study import handle_angles
from .lugzone import lug_zone_study, anisotropy
from .neck import find_insets, compare


def lug_centres(handles):
    """handle_angles returns edge peaks; merge ones within 45 deg into lug centres."""
    hs = sorted(h % 360 for h in handles)
    groups = []
    for h in hs:
        if groups and (h - groups[-1][-1]) < 45:
            groups[-1].append(h)
        else:
            groups.append([h])
    if len(groups) > 1 and (groups[0][0] + 360 - groups[-1][-1]) < 45:
        groups[0] = [g - 360 for g in groups[-1]] + groups[0]
        groups.pop()
    return [float(np.mean(g)) % 360 for g in groups]


def run(path, out):
    name = os.path.splitext(os.path.basename(path))[0].replace(" ", "_")
    m = load_mesh(path); m.apply_scale(guess_scale(m))
    o, a = find_axis(m); m = align_to_axis(m, o, a)
    lugs = lug_centres(handle_angles(m))
    res = dict(name=name, lugs_deg=lugs)

    L = lug_zone_study(m, lugs)
    zrows = []
    for lug in L["lugs"]:
        for zn, st in lug["zones"].items():
            zrows.append(dict(lug=lug["lug_deg"], zone=zn, **{k: v for k, v in st.items() if k != "stack"}))
    res["lug_zones"] = zrows
    res["lugs_deg"] = [l["lug_deg"] for l in L["lugs"]]
    # mark direction on open wall: exclude rows/cols near lugs, use the middle 80% of height
    E = L["E"].copy()
    for l in L["lugs"]:
        pass
    Rmed = float(np.median(np.hypot(m.vertices[:, 0], m.vertices[:, 1])))
    res["mark_direction"] = anisotropy(L["Z"], E, Rmed)

    lugs = res["lugs_deg"] or lugs
    angles = [p for p in np.arange(0, 360, 15) if all(abs(((p - h + 180) % 360) - 180) >= 35 for h in lugs)]
    insets, zs, rprof = find_insets(m, angles)
    res["insets"] = [c for c in (compare(m, i) for i in insets) if c]

    # figure: residual map with zones, stacked profiles, neck outline
    fig, ax = plt.subplots(1, 3, figsize=(20, 7), gridspec_kw=dict(width_ratios=[2, 1.2, 1]))
    E = L["E"] * 1000
    lim = np.nanpercentile(np.abs(E), 97) if np.isfinite(E).any() else 1
    ax[0].imshow(E, aspect="auto", origin="lower", cmap="RdBu_r", vmin=-lim, vmax=lim,
                 extent=[0, 360, L["Z"][0], L["Z"][-1]])
    for lug in L["lugs"]:
        ax[0].axhspan(*lug["z_range"], xmin=0, xmax=1, fill=False, ec="k", ls=":")
        ax[0].axvline(lug["lug_deg"], color="k", lw=.5)
    ax[0].set(xlabel="angle (deg)", ylabel="z (mm)",
              title=f"{name}: fine residual (um), lug zones dotted. Vertical stripes = vertical passes")
    for lug in L["lugs"]:
        for zn, st in lug["zones"].items():
            ls = "--" if zn.startswith("control") else "-"
            x = np.arange(len(st["stack"])) * st["deg_per_col"]
            ax[1].plot(x, st["stack"] * 1000, ls, lw=.8, label=f"{lug['lug_deg']:.0f}: {zn}")
    ax[1].set(xlabel="deg across window", ylabel="height-averaged residual (um)",
              title="Stacked over height (solid=protected, dashed=control)")
    ax[1].legend(fontsize=6)
    if rprof is not None:
        ax[2].plot(rprof, zs, "k-")
        for c in res["insets"]:
            ax[2].axhspan(*c["inset_z"], color="tab:orange", alpha=.3)
        ax[2].set(xlabel="radius (mm)", ylabel="z (mm)", title="Neck outline, insets shaded", aspect="equal")
    fig.tight_layout()
    os.makedirs(out, exist_ok=True)
    fig.savefig(os.path.join(out, f"{name}_protected.png"), dpi=90)
    plt.close(fig)
    with open(os.path.join(out, f"{name}_protected.json"), "w") as f:
        json.dump(res, f, indent=2, default=float)
    return res


def _safe(args):
    try:
        return run(*args)
    except Exception as e:
        import traceback; traceback.print_exc()
        return dict(name=os.path.basename(args[0]), error=str(e))


def main():
    args = sys.argv[1:]
    workers = 1
    if "--workers" in args:
        i = args.index("--workers"); workers = int(args[i + 1]); args = args[:i] + args[i + 2:]
    out = "results/protected"
    if "--out" in args:
        i = args.index("--out"); out = args[i + 1]; args = args[:i] + args[i + 2:]
    from concurrent.futures import ProcessPoolExecutor
    with ProcessPoolExecutor(workers) as ex:
        results = list(ex.map(_safe, [(p, out) for p in args]))
    with open(os.path.join(out, "all_protected.json"), "w") as f:
        json.dump(results, f, indent=1, default=float)
    for r in results:
        if "error" in r:
            print("!!", r["name"], r["error"]); continue
        md = r["mark_direction"]
        print(f"== {r['name']}  lugs {np.round(r['lugs_deg'])}  marks: along-height {md['Lz_mm']:.2f} mm, "
              f"around {md['Ls_mm']:.2f} mm, ratio {md['ratio']:.2f} (>1 vertical streaks, <1 rings)")
        for z in r["lug_zones"]:
            print(f"   lug {z['lug']:5.0f} {z['zone']:<28} stack {z['stack_rms_um']:6.1f} um  rough {z['rough_um']:6.1f} um  "
                  f"vertical coherence {z['coherence']:5.2f}  period {z['period_cols']*z['deg_per_col']:5.1f} deg (ac {z['period_peak']:.2f})")
        for c in r["insets"]:
            print(f"   corner z {c['corner_z']:.1f} turn {c['corner_turn_deg']:.0f} deg; COLLAR z {c['inset_z'][0]:.1f}-{c['inset_z'][1]:.1f}: centre off body axis {c['centre_offset_um']:.0f} um "
                  f"(body scatter {c['body_centre_scatter_um']:.0f}); round {c['inset']['round_um']:.0f} vs body {c['body']['round_um']:.0f} um; "
                  f"fine texture {c['inset']['fine_um']:.1f} vs {c['body']['fine_um']:.1f} um")


if __name__ == "__main__":
    main()
