"""Template test and centre-path check.

Template test: if a fixed profile board was swept round the jar, every
meridian outline is the same curve, only shifted in/out (centre error) and
tilted (axis tilt). We fit each meridian as  median(z) + d + a*(z - zc)  and
measure the remaining SHAPE difference (smoothed over 2 mm to drop noise).
Small shape difference => one template fits all sides.

Centre check: at each height fit rho(phi) = R + cx cos phi + cy sin phi.
The centre path c(z) is fitted by a straight line (one set-up, tilted axis)
and by a line with one step (two set-ups); the step model must beat the line
by more than noise to count.
CLI: python -m stonevessel.template MESH... (appends to results/template/template.json)
"""
import json, os, sys
import numpy as np
import trimesh
from scipy.ndimage import gaussian_filter1d
from .axis import find_axis, align_to_axis
from .profile_study import handle_angles, body_range
from .meridian import outer_profile
from .batch import guess_scale

DZ = 0.25


REFINE = int(os.environ.get("JAR_AXIS_REFINE", "2"))


def _sample(m, angles, zs):
    prof, ang = [], []
    for phi in angles:
        r = outer_profile(m, np.radians(phi), zs)
        if np.isnan(r).mean() < 0.2:
            g = ~np.isnan(r); prof.append(np.interp(zs, zs[g], r[g])); ang.append(phi)
    return np.array(prof), np.radians(ang)


def _centre_line(zs, P, ang):
    B = np.c_[np.ones_like(ang), np.cos(ang), np.sin(ang)]
    C = np.linalg.lstsq(B, P, rcond=None)[0]
    A = np.c_[np.ones_like(zs), zs]
    cx = np.linalg.lstsq(A, C[1], rcond=None)[0]; cy = np.linalg.lstsq(A, C[2], rcond=None)[0]
    return cx, cy          # (intercept, slope) each


def profiles(path, n_mer=36, refine=None):
    """Outlines at n_mer angles. The axis is refined `refine` times so that it is
    the best straight line through the fitted slice centres (a mis-tilted axis
    shows up as a straight-line centre drift, which is not a property of the jar)."""
    refine = REFINE if refine is None else refine
    mesh = trimesh.load(path, force="mesh")
    mesh.apply_scale(guess_scale(mesh))
    o, a = find_axis(mesh)
    m = align_to_axis(mesh, o, a)
    hd = handle_angles(m)
    angles = [p for p in np.arange(0, 360, 360 / n_mer)
              if all(abs(((p - h + 180) % 360) - 180) >= 25 for h in hd)]
    z0, z1 = body_range(m, angles)
    zs = np.arange(z0, z1, DZ)
    P, ang = _sample(m, angles, zs)
    for _ in range(refine):
        if len(P) < 6: break
        cx, cy = _centre_line(zs, P, ang)
        d = np.array([cx[1], cy[1], 1.0]); d /= np.linalg.norm(d)
        m.apply_translation([-cx[0], -cy[0], 0])
        R = trimesh.geometry.align_vectors(d, [0, 0, 1])
        m.apply_transform(R)
        P, ang = _sample(m, angles, zs)
    return zs, P, ang


def template_test(zs, P, ang):
    med = np.median(P, 0); zc = zs - zs.mean()
    A = np.c_[np.ones_like(zs), zc]
    shape, noise, d, tilt = [], [], [], []
    for p in P:
        res = p - med
        c, *_ = np.linalg.lstsq(A, res, rcond=None)
        e = res - A @ c
        sm = gaussian_filter1d(e, 2.0 / DZ)
        shape.append(np.sqrt(np.mean(sm ** 2))); noise.append(np.sqrt(np.mean((e - sm) ** 2)))
        d.append(c[0]); tilt.append(c[1])
    d, tilt = np.array(d), np.array(tilt)
    # offsets as an off-centre circle: d = ex cos + ey sin
    B = np.c_[np.ones_like(ang), np.cos(ang), np.sin(ang)]
    cd, *_ = np.linalg.lstsq(B, d, rcond=None)
    left = d - B @ cd
    return dict(shape_diff_um=float(np.median(shape) * 1e3), shape_diff_max_um=float(np.max(shape) * 1e3),
                noise_um=float(np.median(noise) * 1e3),
                offset_range_um=float(np.ptp(d) * 1e3),
                ecc_um=float(np.hypot(cd[1], cd[2]) * 1e3),
                offset_not_circle_um=float(np.sqrt(np.mean(left ** 2)) * 1e3),
                tilt_range_deg=float(np.degrees(np.ptp(np.arctan(tilt)))))


def centre_path(zs, P, ang):
    B = np.c_[np.ones_like(ang), np.cos(ang), np.sin(ang)]
    C, *_ = np.linalg.lstsq(B, P, rcond=None)      # rows: R, cx, cy  per z
    cx, cy = C[1], C[2]
    # per-height jitter: difference from a 3 mm smooth
    s = 3.0 / DZ
    jit = np.sqrt(np.mean((cx - gaussian_filter1d(cx, s)) ** 2 + (cy - gaussian_filter1d(cy, s)) ** 2))
    n = len(zs); zc = zs - zs.mean()
    def line_sse(idx):
        A = np.c_[np.ones(len(idx)), zc[idx]]
        out = 0
        for v in (cx, cy):
            c, *_ = np.linalg.lstsq(A, v[idx], rcond=None); out += ((v[idx] - A @ c) ** 2).sum()
        return out
    full = np.arange(n)
    sse_line = line_sse(full)
    # one step: offset jump at k, common slope
    best = (sse_line, None)
    m = int(4 / DZ)
    for k in range(m, n - m, 2):
        A = np.c_[np.ones(n), zc, (full >= k).astype(float)]
        sse = 0
        for v in (cx, cy):
            c, *_ = np.linalg.lstsq(A, v, rcond=None); sse += ((v - A @ c) ** 2).sum()
        if sse < best[0]:
            best = (sse, k)
    k = best[1]
    step = None
    if k is not None:
        A = np.c_[np.ones(n), zc, (full >= k).astype(float)]
        sx = np.linalg.lstsq(A, cx, rcond=None)[0][2]; sy = np.linalg.lstsq(A, cy, rcond=None)[0][2]
        step = float(np.hypot(sx, sy) * 1e3)
    A = np.c_[np.ones(n), zc]
    slx = np.linalg.lstsq(A, cx, rcond=None)[0][1]; sly = np.linalg.lstsq(A, cy, rcond=None)[0][1]
    # smooth (curved) wander left after the straight line
    lx = cx - A @ np.linalg.lstsq(A, cx, rcond=None)[0]; ly = cy - A @ np.linalg.lstsq(A, cy, rcond=None)[0]
    curve = np.sqrt(np.mean(gaussian_filter1d(lx, s) ** 2 + gaussian_filter1d(ly, s) ** 2))
    return dict(drift_total_um=float(np.hypot(np.ptp(cx), np.ptp(cy)) * 1e3),
                tilt_um_per_mm=float(np.hypot(slx, sly) * 1e3),
                line_rms_um=float(np.sqrt(sse_line / n) * 1e3),
                step_rms_um=float(np.sqrt(best[0] / n) * 1e3),
                step_um=step, step_z=float(zs[k]) if k is not None else None,
                curved_wander_um=float(curve * 1e3), jitter_um=float(jit * 1e3),
                z=[float(zs[0]), float(zs[-1])])


def main():
    out = os.environ.get("JAR_TEMPLATE_OUT", "results/template"); os.makedirs(out, exist_ok=True)
    fn = os.path.join(out, "template.json")
    res = json.load(open(fn)) if os.path.exists(fn) else []
    done = {r["name"] for r in res}
    for p in sys.argv[1:]:
        name = os.path.basename(p)[:-4]
        if name in done: continue
        try:
            zs, P, ang = profiles(p)
            if len(P) < 8 or len(zs) < 60:
                print(name, "skip", flush=True); continue
            r = dict(name=name, sides=len(P), template=template_test(zs, P, ang), centre=centre_path(zs, P, ang))
        except Exception as ex:
            print(name, "ERR", ex, flush=True); continue
        res.append(r); json.dump(res, open(fn, "w"), indent=1)
        t, c = r["template"], r["centre"]
        print(f"{name:18s} sides {len(P):2d} | shape diff {t['shape_diff_um']:5.1f} (max {t['shape_diff_max_um']:5.1f}) noise {t['noise_um']:4.1f} "
              f"| offsets {t['offset_range_um']:5.0f} circle-left {t['offset_not_circle_um']:4.0f} "
              f"| centre drift {c['drift_total_um']:5.0f} line {c['line_rms_um']:4.0f} step-model {c['step_rms_um']:4.0f} "
              f"step {c['step_um'] or 0:4.0f}@{c['step_z'] or 0:5.1f} curve {c['curved_wander_um']:4.0f} jit {c['jitter_um']:4.0f}", flush=True)


if __name__ == "__main__":
    main()
