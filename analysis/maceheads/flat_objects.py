"""Flat objects (maceheads, plates, shallow bowls): roundness and centring about a refined symmetry axis.
Horizontal slicing fails on these: a shallow face cut at a slight tilt spreads over many radii. Instead each mesh
face is classed by its normal, in cylindrical coordinates about the axis:
  steep (|n_r| > |n_z|), facing out (n_r > 0): rim / outer wall      -> 'outer'
  steep, facing in (n_r < 0): macehead hole or bowl inner wall          -> 'inner'
  shallow (|n_z| >= |n_r|), facing up or down: top and bottom faces    -> 'top', 'bottom'
Steep surfaces are binned by height (0.25 mm) and angle (5 deg; median radius per cell); for every height band
with at least 60% of angles filled, r = R + a1 cos + b1 sin + a2 cos2 + b2 sin2 is fitted:
  oval  amplitude of the 2-per-turn term (half its peak-to-peak), um      oor  rms after removing mean and centring, um
Shallow faces are binned by radius (0.25 mm) and angle; z = Z + a1 cos + ... gives tilt (1-per-turn) and warp
(2-per-turn amplitude), um.
Axis: the deposit's +Z, then refined (up to 2 times, kept only if the steep surfaces get rounder) as the line
through the inner band centres (maceheads, if the hole is captured) or the outer band centres.
Per object: medians over bands. offset = inner vs outer centre at the same height (mm); hole line = rms scatter of
inner centres about a straight line (um); taper = change of inner radius per mm of height.
Scanner: Revopoint MetroX; reference ball 2.4 to 7.4 um oval (paper 1); no repeat captures."""
import sys, json, numpy as np, trimesh
import os as _os; _sys_root = _os.path.abspath(__file__).rsplit('/analysis/', 1)[0]; sys.path.insert(0, _sys_root)
from stonevessel.paths import WORK
S = WORK + '/manc/pub'
OBJ = [('1028', 'disc macehead', True), ('2436', 'disc macehead', True), ('2788', 'disc macehead', True),
       ('2801', 'possible macehead', True), ('7254', 'pointed-oval macehead (one side)', True),
       ('1626', 'shallow bowl, hole in base', False), ('6775', 'plate', False), ('11078', 'bowl', False),
       ('11337', 'bowl', False), ('11087', 'calcite bowl, modern forgery', False)]
NA = 72; DZ = 0.25

def frame(m, c0, ax):
    u = np.cross(ax, [1, 0, 0] if abs(ax[0]) < .9 else [0, 1, 0]); u /= np.linalg.norm(u); w = np.cross(ax, u)
    p = m.triangles_center - c0; n = m.face_normals
    x, y, z = p @ u, p @ w, p @ ax; th = np.arctan2(y, x); r = np.hypot(x, y)
    nr = (n @ u) * np.cos(th) + (n @ w) * np.sin(th); nz = n @ ax
    cls = np.where(np.abs(nr) > np.abs(nz), np.where(nr > 0, 0, 1), np.where(nz > 0, 2, 3))
    return x, y, z, th, r, cls, u, w

def harm(th_c, val):
    k = np.isfinite(val)
    if k.mean() < .6: return None
    A = np.c_[np.ones(k.sum()), np.cos(th_c[k]), np.sin(th_c[k]), np.cos(2 * th_c[k]), np.sin(2 * th_c[k])]
    q = np.linalg.lstsq(A, val[k], rcond=None)[0]; r1 = val[k] - A[:, :3] @ q[:3]
    return dict(R=q[0], a1=q[1], b1=q[2], oval=np.hypot(q[3], q[4]), oor=np.sqrt(np.mean(r1 ** 2)))

def bands(key, val, th, nmin=3):
    ab = ((th + np.pi) / (2 * np.pi) * NA).astype(int) % NA; th_c = (np.arange(NA) + .5) / NA * 2 * np.pi - np.pi
    out = {}
    order = np.lexsort((ab, key)); key, ab, val = key[order], ab[order], val[order]
    for kk in np.unique(key):
        s = key == kk
        if s.sum() < NA * nmin * .6: continue
        g = np.full(NA, np.nan); a_s = ab[s]; v_s = val[s]
        for j in np.unique(a_s): g[j] = np.median(v_s[a_s == j])
        h = harm(th_c, g)
        if h: out[kk] = h
    return out

def measure(acc, hole):
    m = trimesh.load(f'{S}/MAN-{acc}.stl', force='mesh'); c0 = m.triangles_center.mean(0); ax = np.array([0., 0., 1.])
    def run(c0, ax):
        x, y, z, th, r, cls, u, w = frame(m, c0, ax)
        B = {}
        for ci, nm in ((0, 'outer'), (1, 'inner')):
            s = cls == ci; B[nm] = bands(np.floor(z[s] / DZ).astype(int), r[s], th[s])
        for ci, nm in ((2, 'top'), (3, 'bottom')):
            s = cls == ci; B[nm] = bands(np.floor(r[s] / DZ).astype(int), z[s], th[s])
        if hole and B['inner']:   # keep only inner bands well inside the outer ones (the hole, not an undercut)
            Ro = np.median([h['R'] for h in B['outer'].values()]) if B['outer'] else np.inf
            B['inner'] = {k: h for k, h in B['inner'].items() if h['R'] < 0.5 * Ro}
        sc = np.median([h['oor'] for nm in ('outer', 'inner') for h in B[nm].values()]) if (B['outer'] or B['inner']) else np.inf
        return B, u, w, sc
    B, u, w, sc = run(c0, ax)
    for it in range(2):
        use = 'inner' if (hole and len(B['inner']) >= 4) else 'outer'
        if len(B[use]) < 4: break
        T = np.array(sorted(B[use])) * DZ + DZ / 2; C = np.array([(B[use][k]['a1'], B[use][k]['b1']) for k in sorted(B[use])])
        A = np.c_[np.ones(len(T)), T]; kx = np.linalg.lstsq(A, C[:, 0], rcond=None)[0]; ky = np.linalg.lstsq(A, C[:, 1], rcond=None)[0]
        c1 = c0 + kx[0] * u + ky[0] * w; d = ax + kx[1] * u + ky[1] * w; a1 = d / np.linalg.norm(d)
        B1, u1, w1, s1 = run(c1, a1)
        if s1 >= sc: break
        B, u, w, sc, c0, ax = B1, u1, w1, s1, c1, a1
    med = lambda nm, k, f=1e3: float(np.median([h[k] for h in B[nm].values()]) * f) if B[nm] else None
    r = dict(acc=acc, axis_tilt_from_z=float(np.degrees(np.arccos(abs(ax[2])))),
             n_outer=len(B['outer']), out_R=med('outer', 'R', 1), out_oval=med('outer', 'oval'), out_oor=med('outer', 'oor'),
             n_inner=len(B['inner']), in_R=med('inner', 'R', 1), in_oval=med('inner', 'oval'), in_oor=med('inner', 'oor'))
    for nm in ('top', 'bottom'):
        if B[nm]:
            r[nm + '_n'] = len(B[nm]); r[nm + '_tilt'] = float(np.median([np.hypot(h['a1'], h['b1']) for h in B[nm].values()]) * 1e3)
            r[nm + '_warp'] = med(nm, 'oval')
    common = sorted(set(B['outer']) & set(B['inner']))
    if len(common) >= 3:
        r['offset'] = float(np.median([np.hypot(B['inner'][k]['a1'] - B['outer'][k]['a1'], B['inner'][k]['b1'] - B['outer'][k]['b1']) for k in common]))
    if len(B['inner']) >= 4:
        T = np.array(sorted(B['inner'])) * DZ; C = np.array([(B['inner'][k]['a1'], B['inner'][k]['b1']) for k in sorted(B['inner'])])
        A = np.c_[np.ones(len(T)), T]; res = [C[:, j] - A @ np.linalg.lstsq(A, C[:, j], rcond=None)[0] for j in (0, 1)]
        r['hole_line'] = float(np.sqrt(np.mean(res[0] ** 2 + res[1] ** 2)) * 1e3)
        r['taper'] = float(np.polyfit(T, [B['inner'][k]['R'] for k in sorted(B['inner'])], 1)[0]); r['in_span'] = float(np.ptp(T))
    return r

if __name__ == '__main__':
    F = lambda v, f='5.0f': ('-' if v is None else format(v, f)).rjust(int(f.split('.')[0]))
    L = [__doc__, 'acc    kind                              | outer: n  R mm  oval  oor | inner: n  R mm  oval  oor  span taper | offset mm hole-line | top tilt warp | bottom tilt warp (um)']
    out = {}
    for acc, kind, hole in OBJ:
        try: r = measure(acc, hole)
        except Exception as e: L.append(f'{acc} failed: {e!r}'); print(L[-1], flush=True); continue
        out[acc] = dict(r, kind=kind); g = r.get
        L.append(f"{acc:6s} {kind:34s}| {r['n_outer']:4d} {F(g('out_R'),'5.1f')} {F(g('out_oval'))} {F(g('out_oor'))} | {r['n_inner']:4d} {F(g('in_R'),'5.1f')} {F(g('in_oval'))} {F(g('in_oor'))} "
                 f"{F(g('in_span'),'5.1f')} {F(g('taper'),'6.3f')} | {F(g('offset'),'6.2f')} {F(g('hole_line'))} | {F(g('top_tilt'))} {F(g('top_warp'))} | {F(g('bottom_tilt'))} {F(g('bottom_warp'))}"
                 + f"  (axis {r['axis_tilt_from_z']:.2f} deg from Z)")
        print(L[-1], flush=True)
    open('flat_objects.txt', 'w').write('\n'.join(L) + '\n'); json.dump(out, open('flat_objects.json', 'w'), indent=1)
