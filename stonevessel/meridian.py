"""Vertical cuts through the axis: the full outline (outer wall, lip, inner wall, base)
and its curvature.

Why curvature:
* A shape cut in ONE continuous pass by one mechanism has curvature that changes
  smoothly along the outline.
* A COMPOUND shape (arcs/lines from different set-ups or templates joined) has
  near-constant curvature runs ("plateaus") with steps between them. Polishing
  turns each step into a ramp; the ramp width shows how much smoothing happened there.
* Sharp corners (lip, foot, handle edges) become small fillets. Their radius
  is a direct measure of abrasive rounding.
"""
import numpy as np
from trimesh.intersections import mesh_plane


def _chain(seg, tol):
    """Join unordered 2-D segments into polylines; return the longest one."""
    key = lambda p: (int(round(p[0] / tol)), int(round(p[1] / tol)))
    ends = {}
    for i, (a, b) in enumerate(seg):
        ends.setdefault(key(a), []).append((i, 0)); ends.setdefault(key(b), []).append((i, 1))
    used = np.zeros(len(seg), bool)
    best = None
    for s in range(len(seg)):
        if used[s]:
            continue
        used[s] = True
        line = [seg[s][0], seg[s][1]]
        for direction in (1, 0):
            while True:
                p = line[-1] if direction else line[0]
                nxt = [(i, e) for i, e in ends.get(key(p), []) if not used[i]]
                if not nxt:
                    break
                i, e = nxt[0]; used[i] = True
                q = seg[i][1 - e]
                line.append(q) if direction else line.insert(0, q)
        if best is None or len(line) > len(best):
            best = line
    return np.array(best)


def meridian(mesh, phi):
    """Half-plane cut at angle phi (radians) of an axis-aligned mesh.

    Returns (n, 2) array of (rho, z) along the cut, as one polyline.
    """
    d = np.array([np.cos(phi), np.sin(phi), 0.0])
    nrm = np.array([-np.sin(phi), np.cos(phi), 0.0])
    seg = mesh_plane(mesh, plane_normal=nrm, plane_origin=[0, 0, 0])
    rho = seg @ d
    keep = (rho > 0).all(axis=1)
    seg2 = np.stack([rho[keep], seg[keep][:, :, 2]], axis=-1)
    tol = 1e-4 * np.ptp(mesh.bounds[:, 2])
    return _chain(seg2, tol)


def outer_profile(mesh, phi, zs, band=None):
    """Outer-skin radius rho(z) on the half-plane at angle phi (ignores inner wall)."""
    d = np.array([np.cos(phi), np.sin(phi), 0.0])
    nrm = np.array([-np.sin(phi), np.cos(phi), 0.0])
    seg = mesh_plane(mesh, plane_normal=nrm, plane_origin=[0, 0, 0])
    rho = seg @ d
    keep = (rho > 0).all(axis=1)
    a = np.c_[rho[keep][:, 0], seg[keep][:, 0, 2]]
    b = np.c_[rho[keep][:, 1], seg[keep][:, 1, 2]]
    # densify each segment, then take max rho per z bin
    t = np.linspace(0, 1, 8)[:, None, None]
    P = (a[None] * (1 - t) + b[None] * t).reshape(-1, 2)
    dz = band or (zs[1] - zs[0])
    idx = np.round((P[:, 1] - zs[0]) / dz).astype(int)
    ok = (idx >= 0) & (idx < len(zs))
    out = np.full(len(zs), np.nan)
    np.fmax.at(out, idx[ok], P[ok, 0])
    return out


def resample(P, step):
    s = np.r_[0, np.cumsum(np.linalg.norm(np.diff(P, axis=0), axis=1))]
    t = np.arange(0, s[-1], step)
    return np.c_[np.interp(t, s, P[:, 0]), np.interp(t, s, P[:, 1])], t


def curvature(P, step, smooth):
    """Signed curvature along an arc-length-resampled polyline.

    `smooth` (same units) is a Gaussian scale. It must exceed the scan noise,
    and it sets the smallest fillet radius that can be resolved (~smooth).
    """
    Q, s = resample(P, step)
    sig = max(smooth / step, 1)
    k = np.arange(-int(4 * sig), int(4 * sig) + 1)
    g = np.exp(-0.5 * (k / sig) ** 2); g /= g.sum()
    # exact moment conditions so a constant/linear signal gives zero (the raw
    # truncated kernels leak position into the derivative)
    dg = -k * g
    dg = dg / (dg * k).sum() / step
    ddg = (k ** 2 - (k ** 2 * g).sum()) * g
    ddg = ddg / (0.5 * (ddg * k ** 2).sum()) / step ** 2
    pad = len(k) // 2
    Qp = np.pad(Q, ((pad, pad), (0, 0)), mode="edge")
    x1, y1 = (np.convolve(Qp[:, j], dg[::-1], "valid") for j in (0, 1))
    x2, y2 = (np.convolve(Qp[:, j], ddg[::-1], "valid") for j in (0, 1))
    kap = (x1 * y2 - y1 * x2) / np.power(x1 ** 2 + y1 ** 2, 1.5)
    return Q, s, kap


def find_corners(s, kap, min_peak, Q):
    """Curvature peaks = fillets/edges. Radius ~ 1/peak curvature; extent from FWHM."""
    a = np.abs(kap)
    out = []
    i = 1
    while i < len(a) - 1:
        if a[i] >= min_peak and a[i] >= a[i - 1] and a[i] >= a[i + 1]:
            lo = i
            while lo > 0 and a[lo] > a[i] / 2:
                lo -= 1
            hi = i
            while hi < len(a) - 1 and a[hi] > a[i] / 2:
                hi += 1
            turn = abs(np.trapezoid(kap[lo:hi + 1], s[lo:hi + 1]))
            out.append(dict(s=float(s[i]), rho=float(Q[i, 0]), z=float(Q[i, 1]),
                            radius=float(1 / a[i]), sign=int(np.sign(kap[i])),
                            width=float(s[hi] - s[lo]), turn_deg=float(np.degrees(turn))))
            i = hi + 1
        else:
            i += 1
    return out


def plateaus(s, kap, rel_tol=0.08, min_len=None):
    """Runs where curvature is ~constant (circular arcs or straight lines)."""
    min_len = min_len or 0.04 * s[-1]
    runs, i, n = [], 0, len(kap)
    while i < n:
        j = i + 1
        while j < n:
            seg = kap[i:j + 1]
            span = seg.max() - seg.min()
            if span > rel_tol * max(np.abs(seg).mean(), 1e-3 / max(s[-1], 1e-9) * 50):
                break
            j += 1
        if s[j - 1] - s[i] >= min_len:
            runs.append(dict(s0=float(s[i]), s1=float(s[j - 1]), radius=float(1 / np.mean(kap[i:j])) if abs(np.mean(kap[i:j])) > 1e-9 else float("inf")))
            i = j
        else:
            i += 1
    return runs
