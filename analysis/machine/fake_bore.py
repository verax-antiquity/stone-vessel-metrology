"""Fake jars with a known bore offset, run through wallmap.py + wall_an.py.
Outer: smooth jar profile (R 20-40 mm, 80 mm tall), optionally oval. Inner: bore radius 8 mm less, its axis
shifted by a known offset (and optionally tilted). 20 um noise on every vertex. If the method is sound, it
reports 1-per-turn ~= the offset, ~0 for a centred bore, and does not turn an outside oval into an offset."""
import sys, numpy as np, trimesh
out = sys.argv[1]; rng = np.random.default_rng(1)
NA, NZ = 720, 321
th = np.linspace(0, 2*np.pi, NA, endpoint=False); z = np.linspace(0, 80, NZ)
R = 20 + 20*np.sin(np.pi*z/80)**0.8
def surf(rad, dx, dy, tilt, oval, sign):
    T, Zg = np.meshgrid(th, z, indexing='ij')
    Rg = rad[None, :] * (1 + oval*np.cos(2*T)/rad[None, :])
    x = Rg*np.cos(T) + dx + tilt*(Zg - 40); y = Rg*np.sin(T) + dy
    V = np.stack([x, y, Zg], -1).reshape(-1, 3) + rng.normal(0, 0.02, (NA*NZ, 3))
    i = np.arange(NA)[:, None]*NZ + np.arange(NZ-1)[None, :]; j = ((np.arange(NA)+1) % NA)[:, None]*NZ + np.arange(NZ-1)[None, :]
    F = np.concatenate([np.stack([i, j, i+1], -1).reshape(-1, 3), np.stack([j, j+1, i+1], -1).reshape(-1, 3)])
    return V, (F if sign > 0 else F[:, ::-1])
cases = {'centred': (0, 0, 0, 0), 'off0.10': (0.10, 0, 0, 0), 'off0.25': (0.25, 0, 0, 0), 'off0.50': (0.5, 0, 0, 0),
         'off1.00': (1.0, 0, 0, 0), 'oval0.3-centred': (0, 0, 0, 0.3), 'tilt0.5deg': (0, 0, np.tan(np.radians(0.5)), 0)}
for n, (dx, dy, tilt, ov) in cases.items():
    Vo, Fo = surf(R, 0, 0, 0, ov, 1); Vi, Fi = surf(R - 8, dx, dy, tilt, 0, -1)
    m = trimesh.Trimesh(np.vstack([Vo, Vi]), np.vstack([Fo, Fi + len(Vo)]), process=False)
    m.export(f'{out}/FB-{n}.stl')
print('ok')
