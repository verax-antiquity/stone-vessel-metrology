"""Edge rounding and joins: is the rounding consistent with ONE abrasive finish?

For each corner seen in the vertical cuts we measure:
  radius   - fillet radius (1 / peak curvature)
  turn     - how sharp the corner was before rounding (degrees of direction change)
  sign     - +1 convex (an exposed edge), -1 concave (an inside join)
  depth    - apex depth removed if a SHARP corner with that turn were rounded
             to that radius: r * (1/cos(turn/2) - 1). For convex edges that is
             material taken off the tip.

Tumbling/loose-abrasive expectation:
  * convex edges: all lose material, more on the most exposed (rim, foot,
    handle tips). Depth should be similar for similarly exposed edges, and the
    same all the way round the jar.
  * concave joins: tumbling barely reaches them, so their radius records the
    TOOL (cutter/grinder radius), not the polish. They are usually sharper
    than convex edges.
  * the same corner varying a lot around the circumference points to hand
    finishing, not a tumble.
"""
import numpy as np

from .meridian import meridian, curvature, find_corners


def corner_survey(mesh, angles_deg, step=0.05, smooth=0.3, min_peak=0.2, skip=None):
    """Find corners on each meridian, then group the same corner across angles."""
    skip = skip or []
    found = []
    for phi in angles_deg:
        if any(abs(((phi - h + 180) % 360) - 180) < 25 for h in skip):
            continue
        P = meridian(mesh, np.radians(phi))
        if len(P) < 50:
            continue
        if P[0, 1] > P[-1, 1]:
            P = P[::-1]
        Q, s, k = curvature(P, step, smooth)
        for c in find_corners(s, k, min_peak, Q):
            c["phi"] = phi
            found.append(c)
    # cluster by (rho, z) position
    groups = []
    for c in sorted(found, key=lambda c: -c["turn_deg"]):
        for g in groups:
            if abs(g[0]["z"] - c["z"]) < 1.5 and abs(g[0]["rho"] - c["rho"]) < 1.5 and g[0]["sign"] == c["sign"]:
                g.append(c); break
        else:
            groups.append([c])
    n_mer = len({c["phi"] for c in found})
    out = []
    for g in groups:
        if len(g) < max(3, 0.5 * n_mer):
            continue          # not a rotational feature (handle, chip, noise)
        r = np.array([c["radius"] for c in g]); t = np.array([c["turn_deg"] for c in g])
        tm = np.radians(t.mean())
        depth = r.mean() * (1 / np.cos(min(tm, np.radians(170)) / 2) - 1)
        out.append(dict(z=float(np.mean([c["z"] for c in g])), rho=float(np.mean([c["rho"] for c in g])),
                        kind="convex edge" if g[0]["sign"] > 0 else "concave join",
                        radius_mm=float(r.mean()), radius_sd=float(r.std()), radius_cv=float(r.std() / r.mean()),
                        turn_deg=float(t.mean()), apex_depth_mm=float(depth), n_angles=len(g)))
    return sorted(out, key=lambda d: d["z"]), found
