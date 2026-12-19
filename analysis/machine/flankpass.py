"""Vertical work beside the handles: can it make the handle-locked oval and flank dips?

Each model starts from a perfect jar (the real jar's mean profile R(z), same angle grid, same handle gaps,
10 um scanner noise) and adds one way of working. The same measures are taken on the real scan and
on every model.

Models
  LATHE      nothing added (fixed-axis turning)
  HAND       random abrasion, oval in a random direction (k^-1.1 spectrum, 15 mm vertical correlation)
  FLANK      a vertical pass on each side of each handle (tool centred 40 deg off the handle, half-width
             30 deg, cos^2 profile). Removal is greatest where the body bulges most (abrader pressed along
             the body) and stops at the handle's underside (5 mm fade). The + side is worked harder (ratio
             'asym'), the same side at both handles (jar turned 180 deg between).
  FLANK-SYM  as FLANK but both sides equal
  FLANK-FULL as FLANK but the pass runs the full height, past the handle
  SPOT       one wide pass centred ON the handle line, below the handle (tool wider than the handle)

Measures
  oval_um    median 2-per-turn amplitude over body slices
  oval_ang   long axis angle from the handle line (90 = narrow along the handles)
  k4_um      4-per-turn amplitude
  asym       deeper flank / shallower flank (mean over both handles)
  sameside   1 if the deeper flank is the same angular side at both handles
  corrW      correlation of the dip (flank minus 90-deg reference) with body radius up the jar
  fade       dip above the handle / deepest dip below it
"""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK, ANALYSIS
import sys, json, numpy as np
from scipy.ndimage import gaussian_filter1d
S = WORK
rng = np.random.default_rng(3)


def load(n):
    d = json.load(open(f'{S}/oor/{n}.json')); a = np.degrees(np.array(d['ang'])); P = np.array(d['P'], float)
    z = np.array(d['z'])
    if P.shape[0] != len(a): P = P.T
    g = np.diff(np.r_[a, a[0] + 360]); hs = [(a[i] + g[i] / 2) % 360 for i in np.where(g > 30)[0]]
    return a, P, z, hs


def sd(a, h): return (a - h + 180) % 360 - 180


def measure(a, P, z, hs, zh):
    ar = np.radians(a); ov = []; ang = []; k4 = []
    for j in range(P.shape[1]):
        y = P[:, j]; k = np.isfinite(y)
        A = np.c_[np.ones(k.sum())] if False else np.c_[np.ones(k.sum()), np.cos(ar[k]), np.sin(ar[k]),
                                                       np.cos(2 * ar[k]), np.sin(2 * ar[k]),
                                                       np.cos(4 * ar[k]), np.sin(4 * ar[k])]
        c, *_ = np.linalg.lstsq(A, y[k], rcond=None)
        ov.append(np.hypot(c[3], c[4])); ang.append(np.degrees(np.arctan2(c[4], c[3])) / 2); k4.append(np.hypot(c[5], c[6]))
    below = z < zh
    ov = np.array(ov); ang = np.array(ang); k4 = np.array(k4)
    m = np.angle(np.mean(np.exp(2j * np.radians(ang[below])))) / 2
    oa = abs(((np.degrees(m) - hs[0]) + 90) % 180 - 90)
    dmin = np.min([np.abs(sd(a, h)) for h in hs], 0)
    ref = np.nanmean(P[(dmin > 70) & (dmin < 110)], 0)
    fl = {}
    for h in hs:
        s = sd(a, h)
        for side, mk in (('+', (s > 25) & (s < 55)), ('-', (s < -25) & (s > -55))):
            fl[(h, side)] = np.nanmean(P[mk], 0) - ref
    ratios = []; deep = []
    for h in hs:
        p, q = fl[(h, '+')][below].mean(), fl[(h, '-')][below].mean()
        lo, hi = sorted([abs(p), abs(q)]); ratios.append(hi / max(lo, 1e-4)); deep.append('+' if p < q else '-')
    dip = np.mean([fl[k] for k in fl], 0)
    cw = np.corrcoef(dip[below], np.nanmean(P, 0)[below])[0, 1]
    above = z > zh + 2
    fade = (dip[above].mean() / dip[below].min()) if above.sum() > 2 else np.nan
    return dict(oval_um=np.median(ov[below]) * 1e3, oval_ang=oa, k4_um=np.median(k4[below]) * 1e3,
                asym=float(np.mean(ratios)), sameside=int(len(set(deep)) == 1), corrW=cw, fade=fade)


def build(model, a, z, hs, R, zh, D0=0.6, asym=3.0):
    F = np.zeros((len(a), len(z)))
    if model == 'HAND':
        for k in range(2, 30):
            amp = 0.05 * k ** -1.1 * (6 if k == 2 else 1)
            ph = rng.uniform(0, 2 * np.pi)
            v = gaussian_filter1d(rng.normal(size=len(z)), 15 / (z[1] - z[0]))
            v = 1 + v / (np.abs(v).max() + 1e-9) * 0.5
            F += amp * np.cos(k * np.radians(a) + ph)[:, None] * v[None, :]
        return F
    if model == 'LATHE': return F
    below = np.clip((zh - z) / 5.0, 0, 1)                         # stops under the handle, 5 mm fade
    bulge = np.clip((R - R.min()) / (R.max() - R.min()), 0, 1)     # pressed abrader takes most at the belly
    for h in hs:
        if model == 'SPOT':
            w = np.cos(np.clip(sd(a, h) / 70, -1, 1) * np.pi / 2) ** 2
            F -= D0 * w[:, None] * (bulge * below)[None, :]
            continue
        for side, g in ((+1, 1.0), (-1, 1.0 if model == 'FLANK-SYM' else 1 / asym)):
            w = np.cos(np.clip(sd(a, h + side * 40) / 30, -1, 1) * np.pi / 2) ** 2
            g *= rng.uniform(0.85, 1.15)
            zf = np.ones_like(z) if model == 'FLANK-FULL' else below
            F -= D0 * g * w[:, None] * (bulge * zf)[None, :]
    return F


if __name__ == '__main__':
    jars = sys.argv[1:] or ['UC5408A-lo', 'UC15607-lo-30deg', 'UC4356-hi', 'UC6226-lo']
    hz = {'UC5408A-lo': 'UC5408A-lo', 'UC15607-lo-30deg': 'UC15607-lo-30deg', 'UC4356-hi': 'UC4356-hi', 'UC6226-lo': 'UC6226-lo'}
    cols = ['oval_um', 'oval_ang', 'k4_um', 'asym', 'sameside', 'corrW', 'fade']
    print(f"{'source':28s} " + ' '.join(f"{c:>9s}" for c in cols))
    out = {}
    for n in jars:
        a, P, z, hs = load(n)
        zh = json.load(open(f'{S}/feat/{hz.get(n, n)}.json'))['handle_z'] - 4   # handle underside approx
        R = np.nanmean(P, 0)
        rows = {'REAL ' + n: measure(a, P, z, hs, zh)}
        for mdl in ['LATHE', 'HAND', 'FLANK', 'FLANK-SYM', 'FLANK-FULL', 'SPOT']:
            vals = []
            for rep in range(5):
                F = build(mdl, a, z, hs, R, zh, D0=0.6)
                Q = R[None, :] + F + rng.normal(0, 0.010, F.shape)
                Q[~np.isfinite(P)] = np.nan
                vals.append(measure(a, Q, z, hs, zh))
            rows['  ' + mdl] = {c: float(np.nanmedian([v[c] for v in vals])) for c in cols}
        for k, r in rows.items():
            print(f"{k:28s} " + ' '.join(f"{r[c]:9.2f}" for c in cols))
        print()
        out[n] = {k: {c: float(r[c]) for c in cols} for k, r in rows.items()}
    json.dump(out, open(ANALYSIS + '/machine/flankpass.json', 'w'), indent=1)
