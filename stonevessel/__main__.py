"""Usage:
  python -m stonevessel analyse scans/vase.stl [--out results] [--slices 80]
  python -m stonevessel synth --process indexed --index 24 --tumble 3 out.stl
"""
import argparse
import json
import os

from .io import load_mesh
from .analysis import analyse
from .report import write_report, summary
from .synth import make_jar


def main():
    p = argparse.ArgumentParser(prog="stonevessel")
    sub = p.add_subparsers(dest="cmd", required=True)
    a = sub.add_parser("analyse", help="analyse one or more scans")
    a.add_argument("paths", nargs="+")
    a.add_argument("--out", default="results")
    a.add_argument("--slices", type=int, default=80)
    a.add_argument("--max-order", type=int, default=90)
    a.add_argument("--scale", type=float, default=1.0,
                   help="multiply scan coordinates to get mm (25.4 for inch scans, 10 for cm)")
    pr = sub.add_parser("profile", help="one-pass vs compound outline; edge rounding survey")
    pr.add_argument("paths", nargs="+")
    pr.add_argument("--out", default="results")
    pr.add_argument("--scale", type=float, default=1.0)
    pr.add_argument("--max-arcs", type=int, default=5)
    s = sub.add_parser("synth", help="make a synthetic test jar")
    s.add_argument("out")
    s.add_argument("--process", choices=["lathe", "indexed"], default="indexed")
    s.add_argument("--index", type=int, default=24)
    s.add_argument("--tumble", type=float, default=0.0, help="edge rounding, degrees")
    s.add_argument("--no-handles", action="store_true")
    s.add_argument("--noise", type=float, default=0.01, help="scanner noise, mm")
    args = p.parse_args()

    if args.cmd == "synth":
        m = make_jar(args.process, args.index, args.tumble, not args.no_handles, args.noise)
        m.export(args.out)
        print("wrote", args.out)
        return
    if args.cmd == "profile":
        from .profile_study import study
        for path in args.paths:
            name = os.path.splitext(os.path.basename(path))[0]
            m = load_mesh(path); m.apply_scale(args.scale)
            S = study(m, args.out, name, max_arcs=args.max_arcs)
            print(f"{name}: handles at {S['handle_angles_deg']} deg, body z {S['body_z_range_mm']}, "
                  f"noise floor {S['noise_floor_um']:.0f} um")
            for x in S["models"]:
                print(f"  {x['model']:<28} RMS {x['rms_um']:6.0f} um  max {x['max_um']:6.0f} um")
            for j in S["joins"]:
                print(f"  join: d-kappa {j['delta_kappa']:.4f}/mm -> blend 10 mm needs {j['blend_10mm_um']:.0f} um, 20 mm {j['blend_20mm_um']:.0f} um")
            for c in S["corners"]:
                print(f"  corner z={c['z']:5.1f} {c['kind']:<12} turn {c['turn_deg']:4.0f} deg  r={c['radius_mm']:.2f}+/-{c['radius_sd']:.2f} mm  apex depth {c['apex_depth_mm']*1000:4.0f} um  ({c['n_angles']} angles)")
        return
    for path in args.paths:
        name = os.path.splitext(os.path.basename(path))[0]
        m = load_mesh(path)
        m.apply_scale(args.scale)
        A = analyse(m, n_slices=args.slices, max_order=args.max_order)
        write_report(A, args.out, name)
        sm = summary(A)
        print(f"{name}: height {sm['height']:.1f} mm, max radius {sm['max_radius']:.1f} mm")
        print(f"  {name}: {sm['verdict']}\n  profile arcs: {sm['n_profile_arcs']}, "
              f"median roundness RMS {sm['roundness_rms_median_mm']*1000:.1f} um, "
              f"axis wander RMS {sm['axis_wander_rms_mm']*1000:.0f} um")


if __name__ == "__main__":
    main()
