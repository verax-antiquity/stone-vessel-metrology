"""Full outer outline of a vessel (base underside, foot, body, shoulder, neck, lip, rim top) at many angles,
and the outline through the handles. Writes outline_<name>.json for the machine study and animation."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import sys, json, numpy as np
from stonevessel.io import load_mesh
from stonevessel.axis import find_axis, align_to_axis
from stonevessel.meridian import meridian, resample

def outer_path(P):
    """From the loop of a meridian cut, the outer path: from the base (lowest point nearest the axis) round the
    outside to the top of the rim."""
    P = np.asarray(P)
    if P[0, 1] > P[-1, 1]: P = P[::-1]
    i0 = np.argmin(P[:, 1] + 0.02 * P[:, 0]); itop = np.argmax(P[:, 1])
    a, b = sorted((i0, itop)); seg = P[a:b + 1]
    other = np.r_[P[b:], P[:a + 1]] if True else None
    # keep the branch that lies further out on average
    return seg if seg[:, 0].mean() >= other[:, 0].mean() else other[::-1] if other[0, 1] > other[-1, 1] else other

def main(path, name, nang=72, flip=False):
    m = load_mesh(path)
    if m.extents.max() < 20: m.apply_scale(25.4)          # UnchartedX files are in inches
    o, ax = find_axis(m); m = align_to_axis(m, o, ax)
    if flip: m.vertices[:, 2] *= -1; m.invert()          # rim was at the bottom
    # re-centre: least-squares circle through outer-skin points at several heights away from the ends
    V = m.vertices; zlo, zhi = np.percentile(V[:, 2], [20, 80]); cs = []
    for zc in np.linspace(zlo, zhi, 9):
        q = V[np.abs(V[:, 2] - zc) < 0.3]; rr = np.hypot(q[:, 0], q[:, 1]); q = q[rr > np.percentile(rr, 60)]
        A = np.c_[2 * q[:, 0], 2 * q[:, 1], np.ones(len(q))]; c = np.linalg.lstsq(A, (q[:, :2]**2).sum(1), rcond=None)[0]; cs.append(c[:2])
    c = np.median(cs, 0); m.vertices[:, :2] -= c; print('re-centred by', np.round(c, 3), 'mm')
    if np.mean(m.vertices[:, 2]) - m.bounds[0, 2] > m.bounds[1, 2] - np.mean(m.vertices[:, 2]): pass
    outs = []
    for phi in np.linspace(0, 2 * np.pi, nang, endpoint=False):
        try:
            P = meridian(m, phi); P = max(P, key=len) if isinstance(P, list) else P
            Q, _ = resample(outer_path(P), 0.2); outs.append((phi, Q))
        except Exception as e: print('skip', np.degrees(phi), e)
    # handle angles: where the outline stands furthest out compared with the others
    zg = np.linspace(m.bounds[0, 2], m.bounds[1, 2], 300)
    def rmax(Q):
        r = np.full(len(zg), np.nan); idx = np.clip(np.searchsorted(zg, Q[:, 1]), 0, len(zg) - 1)
        for i, rr in zip(idx, Q[:, 0]): r[i] = rr if np.isnan(r[i]) else max(r[i], rr)
        return r
    Rm = np.array([rmax(Q) for _, Q in outs]); med = np.nanmedian(Rm, 0)
    excess = np.nanmax(Rm - med[None], 1); h = [i for i in range(len(outs)) if excess[i] > 5.0]
    hd = [outs[i][0] for i in h]
    body = [i for i in range(len(outs)) if all(abs((outs[i][0] - a + np.pi) % (2*np.pi) - np.pi) > np.radians(40) for a in hd)]
    print(f"{name}: {len(outs)} outlines, handle angles {[round(np.degrees(outs[i][0])) for i in h]}, height {np.ptp(m.bounds[:,2]):.1f} mm")
    out = dict(name=name, excess=[float(x) for x in excess], all_phi=[float(p) for p,_ in outs], body=[outs[i][1].round(3).tolist() for i in body], body_phi=[float(outs[i][0]) for i in body],
               handle=[outs[i][1].round(3).tolist() for i in h], handle_phi=[float(outs[i][0]) for i in h])
    json.dump(out, open(f'{_A}/wholeprofile/outline_{name}.json', 'w'))

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2], flip='--flip' in sys.argv)
