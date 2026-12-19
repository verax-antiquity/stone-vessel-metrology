"""Horizontal cross-sections of an axis-aligned vessel (axis = +Z)."""
import numpy as np
from trimesh.intersections import mesh_plane


def _segments(mesh, z):
    """Raw section segments (n, 2, 2) at height z; no path stitching needed."""
    seg = mesh_plane(mesh, plane_normal=[0, 0, 1], plane_origin=[0, 0, z])
    return seg[:, :, :2] if len(seg) else None


def slice_points(mesh, z, outer_only=True):
    """XY points of the cross-section at height z (outer wall only by default)."""
    seg = _segments(mesh, z)
    if seg is None:
        return None
    pts = seg.reshape(-1, 2)
    if not outer_only or len(pts) < 10:
        return pts
    # keep the outer wall: points beyond the median radius about the centroid
    c = pts.mean(0)
    r = np.linalg.norm(pts - c, axis=1)
    return pts[r >= np.percentile(r, 40)] if np.ptp(r) > 0.15 * r.max() else pts


def fit_circle(pts):
    """Least-squares circle (Kasa, then Gauss-Newton). Returns cx, cy, r, rms residual."""
    x, y = pts[:, 0], pts[:, 1]
    A = np.c_[2 * x, 2 * y, np.ones(len(x))]
    (cx, cy, c), *_ = np.linalg.lstsq(A, x * x + y * y, rcond=None)
    r = np.sqrt(c + cx * cx + cy * cy)
    for _ in range(10):
        dx, dy = x - cx, y - cy
        d = np.hypot(dx, dy)
        J = np.c_[-dx / d, -dy / d, -np.ones_like(d)]
        step, *_ = np.linalg.lstsq(J, -(d - r), rcond=None)
        cx, cy, r = cx + step[0], cy + step[1], r + step[2]
        if np.abs(step).max() < 1e-9:
            break
    res = np.hypot(x - cx, y - cy) - r
    return cx, cy, r, float(np.sqrt(np.mean(res ** 2)))


def fit_circle_robust(pts, rounds=4, k=4.0):
    """Circle fit that ignores lugs, handles and interior-wall points (trimmed refits)."""
    keep = np.ones(len(pts), bool)
    for _ in range(rounds):
        cx, cy, r, _ = fit_circle(pts[keep])
        res = np.hypot(pts[:, 0] - cx, pts[:, 1] - cy) - r
        mad = np.median(np.abs(res[keep])) * 1.4826 + 1e-12
        new = np.abs(res) < k * mad
        if new.sum() < 10 or (new == keep).all():
            break
        keep = new
    cx, cy, r, rms = fit_circle(pts[keep])
    return cx, cy, r, rms


def radial_samples(mesh, z, n_theta=1440, centre=(0.0, 0.0)):
    """Outer radius r(theta) at height z on a uniform angle grid (NaN where no data).

    Takes the max radius per angular bin, i.e. the outer skin, and interpolates
    small gaps.
    """
    seg = _segments(mesh, z)
    if seg is None:
        return None
    pts = densify(seg, n_min=4 * n_theta) - np.asarray(centre)
    th = np.arctan2(pts[:, 1], pts[:, 0]) % (2 * np.pi)
    r = np.hypot(pts[:, 0], pts[:, 1])
    out = np.full(n_theta, np.nan)
    idx = (th / (2 * np.pi) * n_theta).astype(int) % n_theta
    np.fmax.at(out, idx, r)
    good = ~np.isnan(out)
    if good.sum() < n_theta * 0.3:
        return None
    t = np.arange(n_theta)
    out = np.interp(t, t[good], out[good], period=n_theta)
    return out


def densify(seg, n_min=4000):
    """Resample (n, 2, 2) segments so the section has at least ~n_min points."""
    d = seg[:, 1] - seg[:, 0]
    L = np.linalg.norm(d, axis=1)
    step = max(L.sum() / n_min, 1e-12)
    k = np.maximum(np.ceil(L / step).astype(int), 1)
    rep = np.repeat(np.arange(len(seg)), k)
    frac = np.concatenate([np.arange(n) / n for n in k]) if len(k) < 200000 else \
        (np.arange(k.sum()) - np.repeat(np.cumsum(k) - k, k)) / np.repeat(k, k)
    return seg[rep, 0] + d[rep] * frac[:, None]
