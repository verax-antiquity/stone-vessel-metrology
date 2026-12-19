"""Single-view check: does each raw view, on its own, contain the oval?

Each .vld2 holds six 16-bit depth images (1024 px = half the 2048 px sensor of the stored intrinsics),
one per turntable view, plus the six view alignments.

Per view:
  1. Render the fused mesh's camera depth into the same pixel grid (z-buffer of its vertices, 0.5 px).
  2. Grid-search a small pixel offset (du, dv) and fit depth = a*value + b by straight-line regression
     on interior jar pixels (silhouette eroded 3 px, so no edge pixels).
  3. Residual per pixel = view depth minus fused-mesh depth, converted to the distance along the surface
     normal.
  4. Back-project the view's own pixels to 3D (jar frame, using the alignment) and fit the oval from
     that single view alone (a view sees roughly half the jar; the oval repeats every 180 deg, so half
     a turn holds one full cycle).
If stitching had made the oval, single views would not contain it: their residual against the fused
mesh would show a 2-per-turn pattern, and their own oval would differ.
Usage: views.py FILE.vld2 [FILE.vld2 ...]
"""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import ANALYSIS
import sys, re, io, base64, numpy as np
from PIL import Image
from scipy.ndimage import binary_erosion, binary_closing
sys.path.insert(0, ANALYSIS + '/native'); from vld2_compat import load

FX, FY, CX, CY = 2892.4248849962496, 2892.3086436489198, 1031.3748218331668, 1005.5504958139059


def depth(t, j):
    m = re.search(r'<a:Key[^>]*>Values%d</a:Key>\s*<a:Value[^>]*>([^<]+)<' % j, t)
    return np.array(Image.open(io.BytesIO(base64.b64decode(m.group(1))))).astype(float)


def zbuffer(Vm, Ai, du, dv):
    P = np.c_[Vm, np.ones(len(Vm))] @ Ai; zc = -P[:, 2]
    u = (FX * P[:, 0] / zc + CX) * 0.5 + du; v = (FY * P[:, 1] / zc + CY) * 0.5 + dv
    ui, vi = np.round(u).astype(int), np.round(v).astype(int)
    ok = (ui >= 0) & (ui < 1024) & (vi >= 0) & (vi < 1024)
    Z = np.full((1024, 1024), np.inf); np.minimum.at(Z, (vi[ok], ui[ok]), zc[ok])
    Z[~np.isfinite(Z)] = np.nan
    return Z


def axis_frame(V):
    """Jar axis: direction (searched around the PCA axes) that makes horizontal slices most circular."""
    c = V.mean(0); X = V - c; best = None
    for ax in np.linalg.eigh(np.cov(X.T))[1].T:
        for dx in np.linspace(-0.1, 0.1, 9):
            for dy in np.linspace(-0.1, 0.1, 9):
                e1 = np.cross(ax, [1, 0, 0] if abs(ax[0]) < 0.9 else [0, 1, 0]); e1 /= np.linalg.norm(e1); e2 = np.cross(ax, e1)
                a = ax + dx * e1 + dy * e2; a /= np.linalg.norm(a)
                f1 = np.cross(a, e2); f1 /= np.linalg.norm(f1); f2 = np.cross(a, f1)
                h = X @ a; p = np.c_[X @ f1, X @ f2]; sc = 0
                for z0 in np.percentile(h, [25, 40, 55]):
                    k = np.abs(h - z0) < 0.4
                    if k.sum() < 50: sc += 1e3; continue
                    q = p[k]; cc, *_ = np.linalg.lstsq(np.c_[q, np.ones(len(q))], (q ** 2).sum(1), rcond=None)
                    r = np.hypot(q[:, 0] - cc[0] / 2, q[:, 1] - cc[1] / 2); sc += np.percentile(r, 90) - np.percentile(r, 10)
                if best is None or sc < best[0]: best = (sc, a, f1, f2)
    a, f1, f2 = best[1:]
    # centre the axis through the mid-height slice centres
    h = X @ a; cs = []
    for z0 in np.percentile(h, [25, 40, 55]):
        k = np.abs(h - z0) < 0.4; q = np.c_[X[k] @ f1, X[k] @ f2]
        cc, *_ = np.linalg.lstsq(np.c_[q, np.ones(len(q))], (q ** 2).sum(1), rcond=None); cs.append(cc[:2] / 2)
    cs = np.mean(cs, 0); c = c + cs[0] * f1 + cs[1] * f2
    return c, a, f1, f2


def oval(W, c, a, f1, f2, zlim, fixed_centre=True):
    """Per 2 mm height band: radius vs angle -> k=2 amplitude (um) and long-axis angle (deg)."""
    X = W - c; h = X @ a; p = np.c_[X @ f1, X @ f2]; out = []
    for z0 in np.arange(zlim[0], zlim[1], 2.0):
        k = np.abs(h - z0) < 1.0
        if k.sum() < 150: continue
        th = np.arctan2(p[k, 1], p[k, 0]); r = np.hypot(p[k, 0], p[k, 1])
        ths = np.sort(th); gap = np.max(np.diff(np.r_[ths, ths[0] + 2 * np.pi])); arc = 360 - np.degrees(gap)
        if arc < 150: continue
        B = np.c_[np.ones(k.sum()), np.cos(2 * th), np.sin(2 * th)] if fixed_centre else \
            np.c_[np.ones(k.sum()), np.cos(th), np.sin(th), np.cos(2 * th), np.sin(2 * th)]
        cc, *_ = np.linalg.lstsq(B, r, rcond=None); c2 = cc[-2:]
        out.append((z0, np.hypot(*c2) * 1e3, np.degrees(np.arctan2(c2[1], c2[0]) / 2) % 180, arc))
    return np.array(out).reshape(-1, 4)


def run(path):
    d = load(path); Vm, Nm, t = d['V'], d['N'], d['text']
    c, a, f1, f2 = axis_frame(Vm); h = (Vm - c) @ a; zlim = np.percentile(h, [15, 65])
    fo = oval(Vm, c, a, f1, f2, zlim)
    print(f"{path.split('/')[-1]}: fused mesh, oval {np.median(fo[:, 1]):.0f} um at {np.median(fo[:, 2]):.0f} deg ({len(fo)} bands)")
    rows = []
    for j in range(6):
        D = depth(t, j); A = d['A'][j]; Ai = np.linalg.inv(A)
        Z0 = zbuffer(Vm, Ai, 0, 0); m0 = np.isfinite(Z0)
        mask = binary_erosion(binary_closing(m0, iterations=2), iterations=3)
        best = None
        for du in np.arange(-4, 4.01, 1.0):
            for dv in np.arange(10, 26.01, 1.0):
                # shift the measured image instead of re-rendering: compare D(v+dv, u+du) with Z0(v, u)
                vv, uu = np.nonzero(mask); vs, us = vv + int(dv), uu + int(du)
                ok = (vs >= 0) & (vs < 1024) & (us >= 0) & (us < 1024)
                val = D[vs[ok], us[ok]]; z = Z0[vv[ok], uu[ok]]; g = (val < 65000) & np.isfinite(z)
                if g.sum() < 500: continue
                cc = np.corrcoef(val[g], z[g])[0, 1]
                if best is None or abs(cc) > best[0]: best = (abs(cc), du, dv)
        _, du, dv = best
        vv, uu = np.nonzero(mask); vs, us = vv + int(dv), uu + int(du)
        ok = (vs >= 0) & (vs < 1024) & (us >= 0) & (us < 1024); vv, uu, vs, us = vv[ok], uu[ok], vs[ok], us[ok]
        val = D[vs, us]; z = Z0[vv, uu]; g = (val < 65000) & np.isfinite(z)
        sl, ic = np.polyfit(val[g], z[g], 1)
        zm = sl * val + ic; res = zm - z
        keep = g & (np.abs(res - np.median(res[g])) < 1.0)
        sl, ic = np.polyfit(val[keep], z[keep], 1); zm = sl * val + ic; res = zm - z
        keep = g & (np.abs(res - np.median(res[g])) < 0.5)
        # back-project the view's own pixels (at the mesh's pixel position) into the jar frame
        x = (2 * (uu - 0.0) - CX) / FX * zm; y = (2 * (vv - 0.0) - CY) / FY * zm
        W = (np.c_[x, y, -zm, np.ones(len(zm))] @ A)[:, :3][keep]
        vo = oval(W, c, a, f1, f2, zlim)
        X = W - c; th = np.arctan2(X @ f2, X @ f1); hh = X @ a; band = (hh > zlim[0]) & (hh < zlim[1])
        rr = res[keep][band]; B = np.c_[np.ones(band.sum()), np.cos(2 * th[band]), np.sin(2 * th[band])]
        cr, *_ = np.linalg.lstsq(B, rr, rcond=None)
        ovs = f"own oval {np.median(vo[:, 1]):4.0f} um at {np.median(vo[:, 2]):3.0f} deg (arc {np.median(vo[:, 3]):.0f} deg, {len(vo)} bands)" if len(vo) else "own oval: arc too short"
        print(f"   view {j}: corr {best[0]:.4f}, offset ({du:+.0f},{dv:+.0f}) px, {sl*1e3:6.2f} um/count; "
              f"depth residual vs fused: rms {np.std(res[keep])*1e3:4.0f} um, 2-per-turn part {np.hypot(*cr[1:])*1e3:4.0f} um; {ovs}")
        rows.append((j, best[0], np.std(res[keep]) * 1e3, np.hypot(*cr[1:]) * 1e3, *(np.median(vo, 0)[1:3] if len(vo) else (np.nan, np.nan))))
    return np.median(fo[:, 1]), np.median(fo[:, 2]), rows


if __name__ == '__main__':
    for p in sys.argv[1:]:
        run(p)
