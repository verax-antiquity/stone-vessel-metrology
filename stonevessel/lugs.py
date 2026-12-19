"""Detailed lug (handle) geometry. CLI: python -m stonevessel.lugs MESH OUT.json
Same frame as stonevessel.extra. For each lug: a fan of meridians +-20 deg (1 deg), outline every 0.25 mm,
excess over the median body outline. The lug is the connected region around the peak with excess > 1 mm.
Reports: excess-weighted centroid height, top/bottom, peak height, angular width, max proud, and whether
the region runs into the edge of the scan or a gap (truncated -> height not trustworthy)."""
import sys, json, numpy as np
from scipy.ndimage import label
from .extra import frame, cluster
from .meridian import outer_profile

def main(path, out):
    m, hd, zs = frame(path); hs = cluster(hd)
    zb, zt = m.bounds[:, 2]; zall = np.arange(zb + 0.25, zt - 0.25, 0.25)
    body = np.nanmedian([outer_profile(m, np.radians(p), zall) for p in np.arange(0, 360, 5)
                         if all(abs(((p - h + 180) % 360) - 180) >= 30 for h in hs)], 0)
    res = dict(name=path.split('/')[-1][:-4], zb=float(zb), zt=float(zt), lugs=[])
    for h in hs:
        dang = np.arange(-20, 20.5, 1.0)
        E = np.array([outer_profile(m, np.radians(h + d), zall) - body for d in dang])   # (angle, z)
        fin = np.isfinite(E); Ez = np.where(fin, E, -9)
        if not (Ez > 1).any(): continue
        lab, _ = label(Ez > 1.0); i, j = np.unravel_index(np.argmax(Ez), Ez.shape); reg = lab == lab[i, j]
        w = np.where(reg, Ez, 0); zi = np.where(reg.any(0))[0]; ai = np.where(reg.any(1))[0]
        # truncated if the region touches the z ends / fan ends, or borders a NaN cell
        from scipy.ndimage import binary_dilation
        trunc = bool(zi.min() <= 1 or zi.max() >= len(zall) - 2 or ai.min() == 0 or ai.max() == len(dang) - 1
                     or (binary_dilation(reg) & ~fin).sum() > 0.05 * reg.sum())
        # mid-meridian vertical profile through the peak
        res['lugs'].append(dict(angle=float((h + dang[i]) % 360), proud_mm=float(Ez[i, j]),
            z_peak=float(zall[j]), z_centroid=float((w.sum(0) * zall).sum() / w.sum()),
            z_lo=float(zall[zi.min()]), z_hi=float(zall[zi.max()]),
            width_deg=float(dang[ai.max()] - dang[ai.min()] + 1), truncated=trunc,
            r_body_at_peak=float(body[j]) if np.isfinite(body[j]) else None))
    json.dump(res, open(out, 'w')); print(res['name'], 'ok', flush=True)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
