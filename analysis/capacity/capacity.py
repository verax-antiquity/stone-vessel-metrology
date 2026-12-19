"""Interior capacity from slices.
At each height (0.5 mm), take the section of the aligned mesh and find the
innermost closed loop around the axis (the bore). Volume = sum(area * dz).
Coverage: fraction of heights between cavity floor and rim where a closed
bore loop was found; gaps are filled by interpolation of area.
Usage: capacity.py MESH OUT.json
"""
import sys, json, numpy as np, io, contextlib
from stonevessel.extra import frame
from shapely.geometry import Polygon, Point

def main(path, out):
    with contextlib.redirect_stdout(io.StringIO()):
        m, hd, zs = frame(path)
    z0, z1 = m.bounds[0, 2], m.bounds[1, 2]
    Z = np.arange(z0 + 0.25, z1 - 0.25, 0.5)
    A = np.full(len(Z), np.nan); outer = np.full(len(Z), np.nan)
    for i, z in enumerate(Z):
        s = m.section(plane_origin=[0, 0, z], plane_normal=[0, 0, 1])
        if s is None: continue
        try:
            p2, _ = s.to_2D(to_2D=np.array([[1,0,0,0],[0,1,0,0],[0,0,1,-z],[0,0,0,1.]]))
        except Exception: continue
        loops = []
        for d in p2.discrete:
            if len(d) < 20: continue
            if np.linalg.norm(d[0] - d[-1]) > 0.5: continue
            pg = Polygon(d)
            if not pg.is_valid: pg = pg.buffer(0)
            if pg.area > 1 and pg.contains(Point(0, 0)): loops.append(pg.area)
        if len(loops) >= 2: A[i] = min(loops); outer[i] = max(loops)
        elif len(loops) == 1: outer[i] = loops[0]
    ok = np.isfinite(A)
    if ok.sum() < 5:
        json.dump({'name': path, 'error': 'no bore'}, open(out, 'w')); print(path, 'no bore'); return
    zf, zr = Z[ok].min(), Z[ok].max()          # cavity floor .. rim
    inside = (Z >= zf) & (Z <= zr)
    cov = ok[inside].mean()
    Af = np.interp(Z[inside], Z[ok], A[ok])
    V = Af.sum() * 0.5 / 1000.0                # cm3 = mL
    # neck: narrowest bore above widest bore
    iw = np.nanargmax(np.where(inside, A, np.nan))
    above = inside & (Z > Z[iw]) & ok
    zn = Z[above][np.argmin(A[above])] if above.any() else zr
    Vn = Af[Z[inside] <= zn].sum() * 0.5 / 1000.0
    r = dict(name=path.split('/')[-1][:-4], V_rim_mL=V, V_neck_mL=Vn, coverage=cov,
             floor_z=zf - z0, rim_z=zr - z0, H=z1 - z0, Vstone_est_mL=float(np.nansum(outer - np.nan_to_num(A)) * 0.5 / 1000))
    json.dump(r, open(out, 'w')); print(r)

if __name__ == '__main__':
    main(sys.argv[1], sys.argv[2])
