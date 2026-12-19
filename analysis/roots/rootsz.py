import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import sys, json, numpy as np, io, contextlib, trimesh
sys.path.insert(0, WORK)
with contextlib.redirect_stdout(io.StringIO()): import oor_sym as O
from stonevessel.template import _sample, _centre_line, REFINE, DZ
from stonevessel.axis import find_axis, align_to_axis
from stonevessel.profile_study import handle_angles, body_range
from stonevessel.batch import guess_scale
from stonevessel.sections import radial_samples
f, out = sys.argv[1], sys.argv[2]; n = f.rsplit('/', 1)[-1][:-4]
mesh = trimesh.load(f, force='mesh'); mesh.apply_scale(guess_scale(mesh))
o, a = find_axis(mesh); m = align_to_axis(mesh, o, a); hd = handle_angles(m)
angles = [p for p in np.arange(0, 360, 3) if all(abs(((p-h+180) % 360)-180) >= 25 for h in hd)]
z0, z1 = body_range(m, angles); zs = np.arange(z0, z1, DZ); P, ang = _sample(m, angles, zs)
for _ in range(REFINE):
    cx, cy = _centre_line(zs, P, ang); d = np.array([cx[1], cy[1], 1.0]); d /= np.linalg.norm(d)
    m.apply_translation([-cx[0], -cy[0], 0]); m.apply_transform(trimesh.geometry.align_vectors(d, [0, 0, 1])); P, ang = _sample(m, angles, zs)
N = 720; th = np.arange(N) * 2*np.pi/N; res = []
for z in np.arange(0.5, m.bounds[1,2], 1.0):
    r = radial_samples(m, z, N)
    if r is None: continue
    res.append(dict(z=float(z), r=[None if not np.isfinite(v) else float(v) for v in r]))
json.dump(dict(name=n, hd=[float(x) for x in hd], hline=O.out[n]['hline'], z0=float(z0), z1=float(z1), H=float(m.bounds[1,2]), slices=res), open(out, 'w'))
print(n, 'ok', hd, flush=True)
