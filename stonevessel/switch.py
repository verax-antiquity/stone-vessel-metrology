"""Switching-mechanism test for jar profiles.

A tool that is switched between curve generators as it slides up the jar
leaves a wall whose curvature is piecewise CONSTANT (one arc per generator)
with jumps at the switch heights, and the switch heights are the same all the
way round. A single smooth generator (string, trammel, bent lath) leaves a
smoothly varying curvature instead.

For each vessel:
  * curvature k(z) of the median body profile (smoothed 3 mm)
  * fit k with K constant pieces (free breaks, dynamic programming) and with a
    smooth spline of the same number of parameters; compare residuals
  * locate each break on every meridian separately -> spread of switch heights
CLI: python -m stonevessel.switch MESH... --out results/switch
"""
import argparse, json, os, sys
import numpy as np
import trimesh
from .axis import find_axis, align_to_axis
from .profile_study import handle_angles, body_range
from .meridian import outer_profile
from .batch import guess_scale

SMOOTH = 3.0   # mm
DZ = 0.25


def kappa_z(r, dz=DZ, smooth=SMOOTH):
    """Curvature of the outline rho(z) (as a plane curve), Gaussian-smoothed."""
    from scipy.ndimage import gaussian_filter1d
    sig = smooth / dz
    r1 = gaussian_filter1d(r, sig, order=1, mode="nearest") / dz
    r2 = gaussian_filter1d(r, sig, order=2, mode="nearest") / dz ** 2
    return -r2 / (1 + r1 ** 2) ** 1.5


def seg_const(k, K, min_len):
    """Best K-piece constant fit (DP). Returns breaks (indices) and SSE."""
    n = len(k)
    c1 = np.r_[0, np.cumsum(k)]; c2 = np.r_[0, np.cumsum(k * k)]
    def sse(i, j):
        m = j - i
        return c2[j] - c2[i] - (c1[j] - c1[i]) ** 2 / m
    INF = 1e30
    D = np.full((K + 1, n + 1), INF); B = np.zeros((K + 1, n + 1), int)
    D[0, 0] = 0
    for q in range(1, K + 1):
        for j in range(q * min_len, n + 1):
            best, arg = INF, 0
            for i in range((q - 1) * min_len, j - min_len + 1):
                if D[q - 1, i] < INF:
                    v = D[q - 1, i] + sse(i, j)
                    if v < best:
                        best, arg = v, i
            D[q, j], B[q, j] = best, arg
    br, j = [], n
    for q in range(K, 0, -1):
        i = B[q, j]; br.append(i); j = i
    return sorted(br)[1:], D[K, n]


def smooth_fit(k, K):
    """Spline with the same number of free parameters (2K-1) as K constants."""
    from scipy.interpolate import LSQUnivariateSpline
    x = np.arange(len(k), dtype=float)
    nint = max(2 * K - 1 - 3, 0)
    t = np.linspace(0, len(k) - 1, nint + 2)[1:-1]
    s = LSQUnivariateSpline(x, k, t, k=3)
    return ((k - s(x)) ** 2).sum()


def local_break(k, b, w):
    """Refit one break position within +-w samples on a single meridian."""
    lo, hi = max(b - 2 * w, 1), min(b + 2 * w, len(k) - 1)
    best, arg = 1e30, b
    for i in range(max(b - w, lo + 1), min(b + w, hi - 1)):
        a, c = k[lo:i], k[i:hi]
        v = ((a - a.mean()) ** 2).sum() + ((c - c.mean()) ** 2).sum()
        if v < best:
            best, arg = v, i
    return arg


def analyse(path, n_mer=24, Kmax=5):
    mesh = trimesh.load(path, force="mesh")
    mesh.apply_scale(guess_scale(mesh))
    o, a = find_axis(mesh)
    m = align_to_axis(mesh, o, a)
    hd = handle_angles(m)
    angles = [p for p in np.arange(0, 360, 360 / n_mer)
              if all(abs(((p - h + 180) % 360) - 180) >= 25 for h in hd)]
    z0, z1 = body_range(m, angles)
    zs = np.arange(z0, z1, DZ)
    prof = []
    for phi in angles:
        r = outer_profile(m, np.radians(phi), zs)
        if np.isnan(r).mean() < 0.2:
            g = ~np.isnan(r); prof.append(np.interp(zs, zs[g], r[g]))
    prof = np.array(prof)
    if len(prof) < 4 or len(zs) < 80:
        return None
    # trim smoothing edge effects
    e = int(SMOOTH / DZ)
    kmed = kappa_z(np.median(prof, 0))[e:-e]
    zk = zs[e:-e]
    kmer = np.array([kappa_z(p)[e:-e] for p in prof])
    noise = np.median(np.std(kmer - kmed, axis=1))   # meridian scatter of curvature
    min_len = int(4 / DZ)                              # pieces at least 4 mm
    rows = []
    for K in range(1, Kmax + 1):
        if K * min_len > len(kmed):
            break
        br, s_c = seg_const(kmed, K, min_len)
        s_s = smooth_fit(kmed, K) if K > 1 else s_c
        rows.append(dict(K=K, breaks_z=[float(zk[b]) for b in br],
                         rms_const=float(np.sqrt(s_c / len(kmed))),
                         rms_smooth=float(np.sqrt(s_s / len(kmed)))))
    # choose K: smallest whose constant fit is within meridian noise
    pick = next((r for r in rows if r["rms_const"] < noise), rows[-1])
    # spread of each break around the jar
    br_idx = [int(np.argmin(abs(zk - z))) for z in pick["breaks_z"]]
    spreads, jumps = [], []
    for b in br_idx:
        zz = [zk[local_break(km, b, int(3 / DZ))] for km in kmer]
        spreads.append(float(np.std(zz)))
        L, R = kmed[max(b - min_len, 0):b], kmed[b:b + min_len]
        jumps.append(float(abs(R.mean() - L.mean())))
    # null: same break-spread on a smooth-only curvature (breaks are arbitrary)
    return dict(name=os.path.basename(path)[:-4], z_range=[float(z0), float(z1)],
                meridians=len(prof), kappa_noise=float(noise), fits=rows,
                chosen_K=pick["K"], breaks_z=pick["breaks_z"],
                break_spread_mm=spreads, kappa_jump=jumps,
                radii_mm=[float(1 / v) if abs(v) > 1e-6 else None for v in
                          [kmed[i:j].mean() for i, j in zip([0] + br_idx, br_idx + [len(kmed)])]])


# ---------------------------------------------------------- shape-space fits
from scipy.optimize import least_squares


def _curve(x0, th0, L, kfun, zs, n=1500, thfun=None):
    s = np.linspace(0, L, n); ds = s[1] - s[0]
    th = th0 + (thfun(s) if thfun else np.r_[0, np.cumsum(kfun(s)[:-1] * ds)])
    x = x0 + np.r_[0, np.cumsum(np.cos(th[:-1]) * ds)]
    z = zs[0] + np.r_[0, np.cumsum(np.sin(th[:-1]) * ds)]
    if np.any(np.diff(z) <= 0):
        return None
    return np.interp(zs, z, x, right=np.nan)


def _kinit(zs, r, L, edges):
    """Mean curvature of the data in each arc-length fraction bin."""
    s = np.r_[0, np.cumsum(np.hypot(np.diff(zs), np.diff(r)))]
    k = kappa_z(r)
    return np.array([np.mean(k[(s >= a * s[-1]) & (s <= b * s[-1])] if np.any((s >= a * s[-1]) & (s <= b * s[-1])) else [0])
                     for a, b in zip(edges[:-1], edges[1:])])


def _start(zs, r):
    g = np.gradient(r, zs)
    return r[0], np.arctan2(1.0, g[0])


def fit_switched(zs, r, K, tries=6, seed=0):
    """K constant-curvature pieces, tangent joins, free switch points."""
    rng = np.random.default_rng(seed)
    x0, th0 = _start(zs, r)
    L0 = np.sum(np.hypot(np.diff(zs), np.diff(r))) * 1.02
    def model(p):
        if p[2] <= 1: return None
        ks, fr = p[3:3 + K], np.sort(np.clip(p[3 + K:], 0, 1))
        cuts = fr * p[2]
        e = np.r_[0, cuts, p[2]]
        # exact turning angle: continuous in the switch points
        thf = lambda s: sum(k * np.clip(s - a, 0, b - a) for k, a, b in zip(ks, e[:-1], e[1:]))
        return _curve(p[0], p[1], p[2], None, zs, thfun=thf)
    def res(p):
        m = model(p)
        if m is None: return np.full(len(zs), 50.0)
        d = r - m; d[np.isnan(d)] = 50.0; return d
    best = None
    for t in range(tries):
        fr = np.sort(rng.uniform(.1, .9, K - 1)) if t else np.linspace(0, 1, K + 1)[1:-1]
        k0 = _kinit(zs, r, L0, np.r_[0, fr, 1])
        p0 = np.r_[x0, th0, L0, k0, fr]
        lb = np.r_[x0 - 3, th0 - .5, .9 * L0, [-.3] * K, [0] * (K - 1)]
        ub = np.r_[x0 + 3, th0 + .5, 1.6 * L0, [.3] * K, [1] * (K - 1)]
        f = least_squares(res, np.clip(p0, lb + 1e-9, ub - 1e-9), bounds=(lb, ub), x_scale="jac", max_nfev=3000)
        if best is None or f.cost < best.cost: best = f
    p = best.x
    return dict(rms=float(np.sqrt(np.mean(best.fun ** 2))),
                switch_frac=sorted(np.clip(p[3 + K:], 0, 1).tolist()), L=float(p[2]),
                kappas=p[3:3 + K].tolist(), params=2 * K + 2)


def fit_smooth(zs, r, K, tries=3, seed=0):
    """Same number of settings, curvature a smooth (cubic spline) function of arc length."""
    from scipy.interpolate import CubicSpline
    nk = 2 * K - 1
    x0, th0 = _start(zs, r)
    L0 = np.sum(np.hypot(np.diff(zs), np.diff(r))) * 1.02
    rng = np.random.default_rng(seed)
    def model(p):
        if p[2] <= 1: return None
        if nk == 1:
            kf = lambda s: np.full_like(s, p[3])
        else:
            cs = CubicSpline(np.linspace(0, 1, nk), p[3:]); kf = lambda s: cs(s / p[2])
        return _curve(p[0], p[1], p[2], kf, zs)
    def res(p):
        m = model(p)
        if m is None: return np.full(len(zs), 50.0)
        d = r - m; d[np.isnan(d)] = 50.0; return d
    best = None
    for t in range(tries):
        k0 = _kinit(zs, r, L0, np.linspace(0, 1, nk + 1)) if t == 0 else rng.normal(0, .01, nk)
        p0 = np.r_[x0, th0, L0, k0]
        lb = np.r_[x0 - 3, th0 - .5, .9 * L0, [-.3] * nk]
        ub = np.r_[x0 + 3, th0 + .5, 1.6 * L0, [.3] * nk]
        f = least_squares(res, np.clip(p0, lb + 1e-9, ub - 1e-9), bounds=(lb, ub), x_scale="jac", max_nfev=3000)
        if best is None or f.cost < best.cost: best = f
    return dict(rms=float(np.sqrt(np.mean(best.fun ** 2))), params=nk + 3)


def profile_of(path, n_mer=24):
    mesh = trimesh.load(path, force="mesh")
    mesh.apply_scale(guess_scale(mesh))
    o, a = find_axis(mesh)
    m = align_to_axis(mesh, o, a)
    hd = handle_angles(m)
    angles = [p for p in np.arange(0, 360, 360 / n_mer)
              if all(abs(((p - h + 180) % 360) - 180) >= 25 for h in hd)]
    z0, z1 = body_range(m, angles)
    zs = np.arange(z0, z1, DZ)
    prof = []
    for phi in angles:
        r = outer_profile(m, np.radians(phi), zs)
        if np.isnan(r).mean() < 0.2:
            g = ~np.isnan(r); prof.append(np.interp(zs, zs[g], r[g]))
    return zs, np.array(prof)


def shape_test(path, Kmax=5):
    zs, prof = profile_of(path)
    if len(prof) < 4 or len(zs) < 60:
        return None
    r = np.median(prof, 0)
    scatter = float(np.median(np.std(prof - prof.mean(1, keepdims=True) - (r - r.mean()), axis=1)))
    arcs, smooth, best_a, best_s, sw = [], [], 1e9, 1e9, {}
    for K in range(1, Kmax + 1):
        fa = fit_switched(zs, r, K, tries=8); fs = fit_smooth(zs, r, K)
        best_a = min(best_a, fa["rms"]); best_s = min(best_s, fs["rms"])
        arcs.append(best_a); smooth.append(best_s)
        sw[K] = dict(z=[float(np.interp(f * fa["L"], np.r_[0, np.cumsum(np.hypot(np.diff(zs), np.diff(r)))], zs)) for f in fa["switch_frac"]],
                     radii=[float(1 / k) if abs(k) > 1e-5 else None for k in fa["kappas"]])
    return dict(name=os.path.basename(path)[:-4], body_z=[float(zs[0]), float(zs[-1])],
                meridians=len(prof), meridian_scatter_um=scatter * 1e3,
                arcs_um=[x * 1e3 for x in arcs], smooth_um=[x * 1e3 for x in smooth], switches=sw)


def main_shape(paths, out):
    os.makedirs(out, exist_ok=True)
    fn = os.path.join(out, "shape_switch.json")
    res = json.load(open(fn)) if os.path.exists(fn) else []
    done = {r["name"] for r in res}
    for p in paths:
        if os.path.basename(p)[:-4] in done:
            continue
        try:
            r = shape_test(p)
        except Exception as ex:
            print(os.path.basename(p), "ERR", ex, flush=True); continue
        if r is None:
            print(os.path.basename(p), "skip", flush=True); continue
        res.append(r)
        a, s_ = r["arcs_um"], r["smooth_um"]
        print(f"{r['name']:20s} body {r['body_z'][1]-r['body_z'][0]:5.1f}mm | arcs K1-5 " + " ".join(f"{x:5.0f}" for x in a)
              + " | smooth " + " ".join(f"{x:5.0f}" for x in s_) + f" | K4 switches {np.round(r['switches'][4]['z'],1)}", flush=True)
        json.dump(res, open(os.path.join(out, "shape_switch.json"), "w"), indent=1)


def main():
    if len(sys.argv) > 1 and sys.argv[1] == "shape":
        return main_shape(sys.argv[2:], "results/switch")
    ap = argparse.ArgumentParser()
    ap.add_argument("meshes", nargs="+"); ap.add_argument("--out", default="results/switch")
    a = ap.parse_args(); os.makedirs(a.out, exist_ok=True)
    res = []
    for p in a.meshes:
        try:
            r = analyse(p)
        except Exception as ex:
            print(p, "ERR", ex, flush=True); continue
        if r is None:
            print(p, "skip"); continue
        res.append(r)
        f = {x["K"]: x for x in r["fits"]}
        K = r["chosen_K"]
        print(f"{r['name']:20s} K={K} const {f[K]['rms_const']*1e3:.2f} smooth {f[K]['rms_smooth']*1e3:.2f} "
              f"noise {r['kappa_noise']*1e3:.2f} (1/m) | breaks {np.round(r['breaks_z'],1)} "
              f"spread {np.round(r['break_spread_mm'],1)} | R {[round(x) if x else None for x in r['radii_mm']]}", flush=True)
        json.dump(res, open(os.path.join(a.out, "switch.json"), "w"), indent=1)


if __name__ == "__main__":
    main()
