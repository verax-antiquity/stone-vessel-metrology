"""Shallow dishes / plates: lathe-or-not tests on the faces, not the wall.

A dish is mostly two faces (upper and under) seen from above, so the wall tools
(r(z) slices) see almost nothing. Here each face is a height map z(r, theta)
about the axis and we ask what a lathe would leave:

  rings      - fine ripple in z(r) that is the same in every angular sector
               (a turned tool track). `ring_coherence` = mean correlation of
               the ripple between sectors; null = sectors shifted in r.
  spokes     - marks constant along r at fixed theta (straight radial passes,
               what a pivoting / vertical-pass cutter leaves on a face).
               `spoke_V` = share of residual variance explained by the
               r-average, against a shuffled null (same idea as the wall V).
  contours   - iso-height contours of each face: roundness (orders >= 2) and
               centre. One chucking => all contours share one centre.
  planes     - rim plane vs foot plane: tilt between them (a lathe facing both
               in one set-up keeps them parallel).

Usage: python -m stonevessel.dish FILE.stl [--out DIR]
"""
import argparse, json, os
import numpy as np

from .io import load_mesh
from .batch import guess_scale
from .axis import find_axis, align_to_axis
from .sections import fit_circle_robust


def _axis(mesh):
    """Dish axis: smallest-variance principal direction; trust find_axis only if close."""
    v = mesh.vertices - mesh.vertices.mean(0)
    w, U = np.linalg.eigh(np.cov(v.T))
    pca = U[:, 0]
    try:
        o, a = find_axis(mesh)
        if abs(a @ pca) > np.cos(np.radians(5)):
            return o, a
    except Exception:
        pass
    return mesh.vertices.mean(0), pca


def faces_maps(m, dr=0.25, nth=360):
    """Upper / under height maps z[r_bin, th_bin] (median of vertices, by normal)."""
    V = m.vertices
    N = m.vertex_normals
    r = np.hypot(V[:, 0], V[:, 1])
    th = np.arctan2(V[:, 1], V[:, 0]) % (2 * np.pi)
    ir = (r / dr).astype(int)
    it = (th / (2 * np.pi) * nth).astype(int) % nth
    nr = ir.max() + 1
    out = {}
    for name, sel in (("upper", N[:, 2] > 0.5), ("under", N[:, 2] < -0.5)):
        Z = np.full((nr, nth), np.nan)
        key = ir[sel] * nth + it[sel]
        z = V[sel, 2]
        order = np.argsort(key)
        key, z = key[order], z[order]
        u, start = np.unique(key, return_index=True)
        med = np.array([np.median(c) for c in np.split(z, start[1:])])
        Z.flat[u] = med
        out[name] = Z
    return out, dr, nth


def _detrend(Z, th):
    """Remove per-ring mean and first harmonic (axis tilt/offset), keep the rest."""
    E = Z.copy()
    for i in range(Z.shape[0]):
        row = Z[i]
        ok = np.isfinite(row)
        if ok.sum() < 0.6 * len(row):
            E[i] = np.nan
            continue
        A = np.c_[np.ones(ok.sum()), np.cos(th[ok]), np.sin(th[ok])]
        c, *_ = np.linalg.lstsq(A, row[ok], rcond=None)
        E[i] = row - (c[0] + c[1] * np.cos(th) + c[2] * np.sin(th))
    return E


def _smooth1(x, n):
    k = np.ones(n) / n
    return np.convolve(x, k, mode="same")


def flat_rows(Z, dr):
    """Rings of the longest smooth stretch of one face (off steps and edges)."""
    good = np.isfinite(Z).mean(1) > 0.8
    prof = np.array([np.nanmedian(z) if g else np.nan for z, g in zip(Z, good)])
    slope = np.abs(np.gradient(prof) / dr)
    good &= np.isfinite(slope) & (slope < 0.1)            # stay on one smooth face, off steps
    # longest contiguous run
    best, cur = [], []
    for i, g in enumerate(good):
        cur = cur + [i] if g else []
        if len(cur) > len(best):
            best = cur
    return np.array(best[2:-2], int)


def ring_test(Z, dr, nth, n_sec=12, smooth_mm=1.0, rng=None):
    """Concentric ripple coherence between angular sectors."""
    rng = rng or np.random.default_rng(0)
    rows = flat_rows(Z, dr)
    if len(rows) < 12:
        return None
    Zs = Z[rows]
    per = nth // n_sec
    prof = []
    for s in range(n_sec):
        p = np.nanmedian(Zs[:, s * per:(s + 1) * per], axis=1)
        p = p - _smooth1(p, max(3, int(smooth_mm / dr)))      # fine ripple only
        prof.append(p[2:-2])
    P = np.array(prof)
    def mean_corr(P):
        C = np.corrcoef(P)
        return float(np.nanmean(C[np.triu_indices(len(P), 1)]))
    rc = mean_corr(P)
    null = [mean_corr(np.array([np.roll(p, rng.integers(3, P.shape[1] - 3)) for p in P]))
            for _ in range(30)]
    ripple_um = float(np.sqrt(np.mean(P.mean(0) ** 2)) * 1000)
    return dict(ring_coherence=rc, ring_null=float(np.mean(null)),
                ring_null_sd=float(np.std(null)), ring_ripple_um=ripple_um,
                r_span_mm=[float(rows[0] * dr), float(rows[-1] * dr)])


def spoke_test(E, rows, rng=None, n_null=30):
    rng = rng or np.random.default_rng(1)
    if len(rows) < 10:
        return None
    X = E[rows]
    X = X - np.nanmedian(X, axis=1, keepdims=True)
    s = np.nanstd(X)
    X = np.clip(X, -4 * s, 4 * s)
    def V(X):
        m = np.nanmean(X, axis=0)
        return float(np.nanvar(m) / np.nanvar(X))
    v = V(X)
    null = [V(np.array([np.roll(x, rng.integers(X.shape[1])) for x in X])) for _ in range(n_null)]
    stack = np.nanmean(X, axis=0)
    return dict(spoke_V=v, spoke_null=float(np.mean(null)), spoke_null_sd=float(np.std(null)),
                spoke_stack_um=float(np.sqrt(np.nanmean(stack ** 2)) * 1000))


def wall_circles(m, min_pts=300):
    """Cylindrical walls (side-facing normals): cluster by radius, fit circles per height.
    One chucking => every wall at every height shares one centre."""
    V, N = m.vertices, m.vertex_normals
    side = np.abs(N[:, 2]) < 0.3
    P = V[side]
    r = np.hypot(P[:, 0], P[:, 1])
    h, e = np.histogram(r, bins=np.arange(0, r.max() + 0.5, 0.5))
    walls, out = [], []
    for i in np.where(h > min_pts)[0]:
        if walls and i == walls[-1][-1] + 1:
            walls[-1].append(i)
        else:
            walls.append([i])
    for w in walls:
        r0, r1 = e[w[0]] - 0.3, e[w[-1] + 1] + 0.3
        Q = P[(r > r0) & (r < r1)]
        zs = np.quantile(Q[:, 2], [0.15, 0.5, 0.85])
        for z in zs:
            S = Q[np.abs(Q[:, 2] - z) < 0.15][:, :2]
            if len(S) < 100 or np.ptp(np.sort(np.arctan2(S[:, 1], S[:, 0]))) < 5.5:
                continue
            cx, cy, R, rms = fit_circle_robust(S)
            d = np.hypot(S[:, 0] - cx, S[:, 1] - cy) - R
            out.append(dict(wall_r=float(R), z=float(z), cx_um=float(cx * 1000), cy_um=float(cy * 1000),
                            roundness_um=float(np.std(d) * 1000), n=int(len(S))))
    return out


def face_runout(Z, dr):
    """Per-ring z(theta) on a face: order-1 (wobble/tilt) and orders>=2 (out-of-flat), um."""
    nth = Z.shape[1]
    out = []
    for i in range(Z.shape[0]):
        row = Z[i]
        if np.isfinite(row).mean() < 0.9:
            continue
        x = np.where(np.isfinite(row), row, np.nanmedian(row))
        F = np.fft.rfft(x - x.mean()) / nth * 2
        o1 = abs(F[1]) * 1000
        hi = np.sqrt(np.sum(np.abs(F[2:30]) ** 2) / 2) * 1000
        out.append(dict(r=float((i + 0.5) * dr), z=float(np.nanmedian(row)), wobble_um=float(o1),
                        flat_err_um=float(hi), phase_deg=float(np.degrees(np.angle(F[1])))))
    return out


def contour_test(m, name, n_levels=8):
    """Iso-z contours of one face: centre and roundness."""
    V, N = m.vertices, m.vertex_normals
    sel = N[:, 2] > 0.5 if name == "upper" else N[:, 2] < -0.5
    P = V[sel]
    r = np.hypot(P[:, 0], P[:, 1])
    keep = r > 2.0
    P = P[keep]
    zs = np.quantile(P[:, 2], np.linspace(0.1, 0.9, n_levels))
    out = []
    band = 0.02
    for z in zs:
        Q = P[np.abs(P[:, 2] - z) < band][:, :2]
        if len(Q) < 200:
            continue
        th = np.arctan2(Q[:, 1], Q[:, 0])
        if np.ptp(np.sort(th)) < 5.5:      # need nearly full circle
            continue
        cx, cy, R, rms = fit_circle_robust(Q)
        d = np.hypot(Q[:, 0] - cx, Q[:, 1] - cy) - R
        t = np.arctan2(Q[:, 1] - cy, Q[:, 0] - cx)
        A = np.c_[np.ones_like(t), np.cos(t), np.sin(t)]
        c, *_ = np.linalg.lstsq(A, d, rcond=None)
        res = d - A @ c
        out.append(dict(z=float(z), R=float(R), cx_um=float(cx * 1000), cy_um=float(cy * 1000),
                        roundness_um=float(np.sqrt(np.mean(res ** 2)) * 1000)))
    return out


def plane_tilt(m):
    """Angle between best planes through the top 3 % (rim) and bottom 3 % (foot)."""
    V = m.vertices
    z = V[:, 2]
    def plane(P):
        c = P.mean(0)
        _, _, vt = np.linalg.svd(P - c)
        n = vt[2]
        return n if n[2] > 0 else -n
    top = V[z > np.quantile(z, 0.97)]
    bot = V[z < np.quantile(z, 0.03)]
    n1, n2 = plane(top), plane(bot)
    return dict(rim_foot_tilt_deg=float(np.degrees(np.arccos(np.clip(n1 @ n2, -1, 1)))),
                rim_tilt_deg=float(np.degrees(np.arccos(abs(n1[2])))),
                foot_tilt_deg=float(np.degrees(np.arccos(abs(n2[2])))))


def analyse_dish(path):
    m = load_mesh(path)
    m.apply_scale(guess_scale(m))
    o, a = _axis(m)
    m = align_to_axis(m, o, a)
    if np.median(m.vertex_normals[m.vertices[:, 2] > np.quantile(m.vertices[:, 2], 0.9), 2]) < 0:
        pass
    maps, dr, nth = faces_maps(m)
    th = (np.arange(nth) + 0.5) / nth * 2 * np.pi
    res = dict(name=os.path.basename(path)[:-4], height_mm=float(np.ptp(m.vertices[:, 2])),
               diam_mm=float(2 * np.hypot(m.vertices[:, 0], m.vertices[:, 1]).max()))
    res.update(plane_tilt(m))
    figs = {}
    for face, Z in maps.items():
        E = _detrend(Z, th)
        r = dict(rings=ring_test(Z, dr, nth), spokes=spoke_test(E, flat_rows(Z, dr)), runout=face_runout(Z, dr))
        res[face] = r
        figs[face] = E
    W = wall_circles(m)
    res["walls"] = W
    if len(W) >= 2:
        c = np.array([[w["cx_um"], w["cy_um"]] for w in W])
        res["wall_centre_spread_um"] = float(np.hypot(*(c - np.median(c, 0)).T).max())
    return res, figs, dr, nth


def plot(res, figs, dr, nth, out_png):
    import matplotlib
    matplotlib.use("Agg")
    import matplotlib.pyplot as plt
    fig, ax = plt.subplots(1, 2, figsize=(14, 5))
    for a_, (face, E) in zip(ax, figs.items()):
        lim = np.nanpercentile(np.abs(E), 98) * 1000 if np.isfinite(E).any() else 1
        im = a_.imshow(E * 1000, aspect="auto", origin="lower", cmap="RdBu_r",
                       vmin=-lim, vmax=lim, extent=[0, 360, 0, E.shape[0] * dr])
        a_.set(title=f"{res['name']} {face} face: z residual (um)", xlabel="angle deg", ylabel="radius mm")
        plt.colorbar(im, ax=a_)
    fig.tight_layout()
    fig.savefig(out_png, dpi=90)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("files", nargs="+")
    ap.add_argument("--out", default="results/dish")
    a = ap.parse_args()
    os.makedirs(a.out, exist_ok=True)
    for f in a.files:
        res, figs, dr, nth = analyse_dish(f)
        with open(os.path.join(a.out, res["name"] + "_dish.json"), "w") as fh:
            json.dump(res, fh, indent=1)
        plot(res, figs, dr, nth, os.path.join(a.out, res["name"] + "_dish.png"))
        print(json.dumps({k: v for k, v in res.items()}, indent=1)[:4000])


if __name__ == "__main__":
    main()
