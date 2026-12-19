"""UC15607 checks.
1) Handle height vs dip: rebuild the profiles() frame, find the heights where the outline at each handle
   angle stands >1 mm proud of the body (the lug), and print the handle-line dip by height next to it.
2) Burial: fine-bump rms (oval removed, 5 mm high-pass) in the lower vs upper half of the measured body,
   on every jar, so UC15607 can be compared with the rest."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import sys, json, io, contextlib, numpy as np, trimesh
sys.path.insert(0, WORK)
from stonevessel.template import _sample, _centre_line, REFINE, DZ
from stonevessel.axis import find_axis, align_to_axis
from stonevessel.profile_study import handle_angles, body_range
from stonevessel.meridian import outer_profile
from stonevessel.batch import guess_scale
from scipy.ndimage import gaussian_filter1d
with contextlib.redirect_stdout(io.StringIO()):
    import oor_sym as O
    from pair_ovaldip import per_z
    from oor_an import resid
PUB = WORK + '/last/pub/'
def frame(path, n_mer=120):
    mesh = trimesh.load(path, force="mesh"); mesh.apply_scale(guess_scale(mesh))
    o, a = find_axis(mesh); m = align_to_axis(mesh, o, a); hd = handle_angles(m)
    angles = [p for p in np.arange(0, 360, 360 / n_mer) if all(abs(((p - h + 180) % 360) - 180) >= 25 for h in hd)]
    z0, z1 = body_range(m, angles); zs = np.arange(z0, z1, DZ); P, ang = _sample(m, angles, zs)
    for _ in range(REFINE):
        cx, cy = _centre_line(zs, P, ang); d = np.array([cx[1], cy[1], 1.0]); d /= np.linalg.norm(d)
        m.apply_translation([-cx[0], -cy[0], 0]); m.apply_transform(trimesh.geometry.align_vectors(d, [0, 0, 1]))
        P, ang = _sample(m, angles, zs)
    return m, hd, zs
print("1) handle height vs dip")
for n in ('UC15607-hi-30deg-pub', 'UC15607-lo-30deg-pub'):
    m, hd, zs = frame(PUB + n + '.stl')
    zall = np.arange(m.bounds[0, 2] + 0.5, m.bounds[1, 2] - 0.5, 0.5)
    body = np.nanmedian([outer_profile(m, np.radians(p), zall) for p in np.arange(0, 360, 15)
                         if all(abs(((p - h + 180) % 360) - 180) >= 30 for h in hd)], 0)
    for h in hd:
        ex = np.nanmax([outer_profile(m, np.radians(h + dh), zall) for dh in (-6, -3, 0, 3, 6)], 0) - body
        lug = zall[ex > 1.0]
        print(f"  {n}: handle at {h:.0f} deg: proud >1 mm at z {lug.min():.1f}-{lug.max():.1f} mm" if len(lug) else f"  {n}: handle {h:.0f}: none found")
    print(f"  {n}: jar z {m.bounds[0,2]:.1f}-{m.bounds[1,2]:.1f}, measured body z {zs[0]:.1f}-{zs[-1]:.1f}")
    z, C, dp = per_z(n, O.out[n]['hline'])
    for i in np.array_split(np.arange(len(z)), 10):
        print(f"     z {z[i].mean():5.1f}: dip {dp[i].mean()*1e3:+5.0f} um")
print("\n2) fine-bump rms, lower vs upper half of the measured body (um)")
rows = []
for n, v in O.out.items():
    if n.startswith(('SYN', 'MASK')) or n.endswith(('F', 'B')) or 'UC15585' in n: continue
    z, a, R = resid(n); M = np.c_[np.cos(2*a), np.sin(2*a)]; R = R - M @ np.linalg.lstsq(M, R, rcond=None)[0]
    R = R - gaussian_filter1d(R, 5/DZ, axis=1); half = len(z)//2
    lo, up = np.sqrt(np.nanmean(R[:, :half]**2))*1e3, np.sqrt(np.nanmean(R[:, half:]**2))*1e3
    rows.append((n, lo, up, lo/up))
for r in sorted(rows, key=lambda r: -r[3]): print(f"  {r[0]:22s} lower {r[1]:5.0f} upper {r[2]:5.0f}  ratio {r[3]:.2f}")
rat = np.array([r[3] for r in rows]); print(f"  all jars: median ratio {np.median(rat):.2f}, middle half {np.percentile(rat,25):.2f}-{np.percentile(rat,75):.2f}")
