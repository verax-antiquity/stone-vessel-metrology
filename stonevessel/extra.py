"""Five extra checks per scan (CLI: python -m stonevessel.extra MESH OUT.json):
1 handle layout: angle between the lugs and their heights (outline >1 mm proud of the body);
2 inside vs outside: per height, circle fits to the outer and inner wall; centre offset and ovals;
3 rim and base: plane fits to the top 1 mm and bottom 1 mm of points, tilt to the axis and height spread;
5 normalised outline (r/Rmax vs z/H) for shape-family comparison. (4 is computed from 1-3 + earlier results.)
Frame: same as template.profiles (find_axis + centre-line refinement)."""
import sys, json, numpy as np, trimesh
from .template import _sample, _centre_line, REFINE, DZ
from .axis import find_axis, align_to_axis
from .profile_study import handle_angles, body_range
from .meridian import outer_profile
from .batch import guess_scale

def frame(path, n_mer=72):
    mesh = trimesh.load(path, force="mesh"); mesh.apply_scale(guess_scale(mesh))
    o, a = find_axis(mesh); m = align_to_axis(mesh, o, a); hd = handle_angles(m)
    angles = [p for p in np.arange(0, 360, 360 / n_mer) if all(abs(((p - h + 180) % 360) - 180) >= 25 for h in hd)]
    z0, z1 = body_range(m, angles); zs = np.arange(z0, z1, DZ); P, ang = _sample(m, angles, zs)
    for _ in range(REFINE):
        if len(P) < 6: break
        cx, cy = _centre_line(zs, P, ang); d = np.array([cx[1], cy[1], 1.0]); d /= np.linalg.norm(d)
        m.apply_translation([-cx[0], -cy[0], 0]); m.apply_transform(trimesh.geometry.align_vectors(d, [0, 0, 1]))
        P, ang = _sample(m, angles, zs)
    return m, hd, zs

def circ(x, y):
    A = np.c_[2*x, 2*y, np.ones_like(x)]; c = np.linalg.lstsq(A, x*x + y*y, rcond=None)[0]
    R = np.sqrt(c[2] + c[0]**2 + c[1]**2); th = np.arctan2(y - c[1], x - c[0]); r = np.hypot(x - c[0], y - c[1]) - R
    M = np.c_[np.cos(2*th), np.sin(2*th)]; ov = np.linalg.lstsq(M, r, rcond=None)[0]
    return c[0], c[1], R, np.hypot(*ov), np.degrees(np.arctan2(ov[1], ov[0]) / 2) % 180, np.std(r - M @ ov)

def cluster(hd):
    out = []
    for h in sorted(hd):
        if out and abs(((h - out[-1][-1] + 180) % 360) - 180) < 25: out[-1].append(h)
        else: out.append([h])
    if len(out) > 1 and abs(((out[0][0] - out[-1][-1] + 180) % 360) - 180) < 25: out[0] += out.pop()
    return [float(np.degrees(np.angle(np.mean(np.exp(1j*np.radians(g)))))) % 360 for g in out]

def main(path, out):
    m, hd, zs = frame(path); res = dict(name=path.split('/')[-1][:-4])
    zb, zt = m.bounds[:, 2]; H = zt - zb
    # 1 handles
    zall = np.arange(zb + 0.5, zt - 0.5, 0.5); hs = cluster(hd)
    body = np.nanmedian([outer_profile(m, np.radians(p), zall) for p in np.arange(0, 360, 10)
                         if all(abs(((p - h + 180) % 360) - 180) >= 30 for h in hs)], 0)
    lugs = []
    for h in hs:
        best = None
        for dh in np.arange(-15, 15.1, 1.5):           # refine the lug angle: most proud direction
            ex = outer_profile(m, np.radians(h + dh), zall) - body
            v = np.nanmax(ex) if np.isfinite(ex).any() else -1
            if best is None or v > best[0]: best = (v, h + dh, ex)
        z = zall[best[2] > 1.0]
        lugs.append(dict(angle=float(best[1] % 360), proud_mm=float(best[0]),
                         z_lo=float(z.min()) if len(z) else None, z_hi=float(z.max()) if len(z) else None))
    res['lugs'] = lugs
    # 2 inside vs outside
    rows = []
    for z in np.linspace(zb + 0.15*H, zb + 0.85*H, 25):
        s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if s is None: continue
        v = s.vertices[:, :2]; r = np.hypot(*v.T); th = np.degrees(np.arctan2(v[:, 1], v[:, 0])) % 360
        ok = np.array([all(abs(((t - h + 180) % 360) - 180) >= 25 for h in hs) for t in th]) if hs else np.ones(len(r), bool)
        v, r, th = v[ok], r[ok], th[ok]
        if len(r) < 100: continue
        Ro = np.percentile(r, 95); outer = r > Ro - 1.0
        inner = (r < Ro - 1.5) & (r > 0.2 * Ro)
        if outer.sum() < 60 or inner.sum() < 60: continue
        # inner must go most of the way round
        if len(np.unique((th[inner] // 10).astype(int))) < 27: continue
        a = circ(*v[outer].T); b = circ(*v[inner].T)
        rows.append(dict(z=float(z), Ro=a[2], Ri=b[2], off_mm=float(np.hypot(a[0]-b[0], a[1]-b[1])),
                         off_dir=float(np.degrees(np.arctan2(b[1]-a[1], b[0]-a[0])) % 360),
                         oval_o=a[3]*1e3, dir_o=a[4], oval_i=b[3]*1e3, dir_i=b[4], rest_i=b[5]*1e3,
                         wall=float(a[2]-b[2])))
    res['inner'] = rows
    # 3 rim and base
    v = m.vertices
    for tag, sel in (('rim', v[:, 2] > zt - 1.0), ('base', v[:, 2] < zb + 1.0)):
        p = v[sel]
        if len(p) < 50: res[tag] = None; continue
        A = np.c_[p[:, 0], p[:, 1], np.ones(len(p))]; c = np.linalg.lstsq(A, p[:, 2], rcond=None)[0]
        res[tag] = dict(tilt_deg=float(np.degrees(np.arctan(np.hypot(c[0], c[1])))),
                        tilt_dir=float(np.degrees(np.arctan2(c[1], c[0])) % 360),
                        spread_um=float(np.std(p[:, 2] - A @ c) * 1e3), n=int(len(p)),
                        radius_mm=float(np.median(np.hypot(p[:, 0], p[:, 1]))))
    # 5 normalised outline
    zz = np.linspace(zb, zt, 101); prof = np.nanmedian([outer_profile(m, np.radians(p), zz) for p in np.arange(0, 360, 10)
                         if all(abs(((p - h + 180) % 360) - 180) >= 30 for h in hs)], 0)
    res['H'] = float(H); res['Rmax'] = float(np.nanmax(prof)); res['profile'] = [None if not np.isfinite(x) else float(x) for x in prof]
    json.dump(res, open(out, 'w'))
    print(res['name'], 'ok', flush=True)

if __name__ == "__main__":
    main(sys.argv[1], sys.argv[2])
