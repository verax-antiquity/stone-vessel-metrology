"""Run both studies over a folder of scans in parallel and write one comparison table.

    python -m stonevessel.batch scans_dir results_dir [--workers 3]

Units: if the largest extent is under 30 the scan is taken to be in inches
(x25.4), otherwise mm. Check the guessed size in the table.
"""
import csv
import glob
import json
import os
import sys
import traceback
from concurrent.futures import ProcessPoolExecutor

import numpy as np


def guess_scale(mesh):
    # inch files here are ~3-6 in across; the smallest mm objects (25.4 mm spheres) must stay mm
    return 25.4 if mesh.extents.max() < 20 else 1.0


def run_one(path, outdir):
    from .io import load_mesh
    from .analysis import analyse
    from .report import write_report, summary
    from .profile_study import study
    name = os.path.splitext(os.path.basename(path))[0].replace(" ", "_")
    row = dict(name=name)
    try:
        m = load_mesh(path)
        sc = guess_scale(m)
        m.apply_scale(sc)
        row.update(scale=sc, height_mm=round(float(m.extents[2]), 1))
        A = analyse(m)
        write_report(A, outdir, name)
        S = summary(A)
        row.update(height_mm=round(S["height"], 1), max_diam_mm=round(2 * S["max_radius"], 1),
                   roundness_um=round(S["roundness_rms_median_mm"] * 1000, 1),
                   axis_wander_um=round(S["axis_wander_rms_mm"] * 1000), indexed=S["indexed"],
                   best_fold=S["best_index"]["order"], fold_prominence=round(S["best_index"]["prominence"], 1),
                   fold_coherence=round(S["best_index"]["coherence"], 2))
        P = study(m, outdir, name)
        mods = {x["model"].split(" (")[0]: x["rms_um"] for x in P["models"]}
        row.update(noise_floor_um=round(P["noise_floor_um"]),
                   fit_arc_um=round(mods.get("arc", np.nan)), fit_ellipse_um=round(mods.get("ellipse", np.nan)),
                   fit_conic_um=round(mods.get("conic", np.nan)),
                   fit_3arc_um=round(mods.get("3-arc tangent chain", np.nan)),
                   fit_5arc_um=round(mods.get("5-arc tangent chain", np.nan)),
                   n_corners=len(P["corners"]),
                   corner_radii_mm=" ".join(f"{c['radius_mm']:.2f}{'+' if c['kind'][0] == 'c' and 'convex' in c['kind'] else '-'}"
                                            for c in P["corners"]))
    except Exception as e:
        row["error"] = f"{type(e).__name__}: {e}"
        traceback.print_exc()
    print(json.dumps(row), flush=True)
    return row


def main():
    src, out = sys.argv[1], sys.argv[2]
    workers = int(sys.argv[sys.argv.index("--workers") + 1]) if "--workers" in sys.argv else 3
    os.makedirs(out, exist_ok=True)
    paths = sorted(glob.glob(os.path.join(src, "*.stl")))
    log = os.path.join(out, "rows.jsonl")
    done = {}
    if os.path.exists(log):            # resumable: skip scans already finished
        for line in open(log):
            r = json.loads(line)
            if "error" not in r:
                done[r["name"]] = r
    todo = [p for p in paths if os.path.splitext(os.path.basename(p))[0].replace(" ", "_") not in done]
    with ProcessPoolExecutor(workers) as ex:
        for r in ex.map(run_one, todo, [out] * len(todo)):
            done[r["name"]] = r
            with open(log, "a") as f:
                f.write(json.dumps(r) + "\n")
    rows = [done[k] for k in sorted(done)]
    keys = []
    for r in rows:
        keys += [k for k in r if k not in keys]
    with open(os.path.join(out, "summary.csv"), "w", newline="") as f:
        w = csv.DictWriter(f, keys)
        w.writeheader(); w.writerows(rows)
    print("wrote", os.path.join(out, "summary.csv"))


if __name__ == "__main__":
    main()
