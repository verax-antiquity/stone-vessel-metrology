"""Review test (paper 2, DeepSeek round 1): lathe-turned blank + vertical hand finishing, and oval lathes.
Note: the VERT fake in fake_jars.py already starts from a round blank (the mean profile) and adds the
flank-pass removal field, so 'lathe then vertical finishing' is the VERT model. What matters is depth.
Kinds (each with scanner errors as in fake_jars):
  LATHE+VERT d   round blank + flank passes scaled so the deepest removal is d mm (0.02 .. 1.0)
  OVAL-CHUCK     lathe with an oval chuck: oval of constant size up the jar (0.1-0.4 mm)
  TWO-LOBE       lathe with a two-lobe master scaled with the radius (oval ~ R, 0.3-0.8%)
  TWO-LOBE+tpl   two-lobe master with a height template: oval ~ (R - R_waist), i.e. built to follow the bulge
Reports % scoring V3=1, the oval size made, and the median removal at the bulge."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import ANALYSIS
import sys, json, numpy as np
sys.path.insert(0, ANALYSIS + '/machine')
import fake_jars as FJ
from flankpass import load, S
from flankpass_fit import field
rng = np.random.default_rng(31); FJ.rng = rng
L = [f"{'jar':18s} {'kind':16s} %V1 %V2 %V3 %V4 | oval um (median) | deepest removal mm"]
out = {}
for n in ['UC5408A-lo', 'UC15607-lo-30deg', 'UC4356-hi', 'UC6226-lo', 'UC14996-lo-pub']:
    a, P, z, hs = load(n); R = np.nanmean(P, 0); real, om_real = FJ.signs(a, P, hs)
    try: zh = json.load(open(f'{S}/feat/{n}.json'))['handle_z'] - 4
    except Exception: zh = z.max()
    L.append(f'{n}: real oval {om_real:.0f} um, real signs {real}')
    ar = np.radians(a)[:, None]
    kinds = [('LATHE+VERT', d) for d in (0.02, 0.05, 0.1, 0.2, 0.4, 1.0)] + [('OVAL-CHUCK', 0), ('TWO-LOBE', 0), ('TWO-LOBE+tpl', 0)]
    for kind, d in kinds:
        V = []; O = []; D = []
        for rep in range(30):
            F = FJ.scanner(a, z); ph = rng.uniform(0, np.pi)
            if kind == 'LATHE+VERT':
                G = field(a, z, hs, R, zh, 90, 20, rng.uniform(1.5, 4), 1)
                G = G / np.nanmax(np.abs(G)) * d; F += G; D.append(d)
            elif kind == 'OVAL-CHUCK':
                F += rng.uniform(0.1, 0.4) * np.cos(2 * (ar - ph))
            elif kind == 'TWO-LOBE':
                F += rng.uniform(0.003, 0.008) * R[None, :] * np.cos(2 * (ar - ph))
            else:
                w = (R - R.min()) / np.ptp(R); F += rng.uniform(0.2, 0.6) * w[None, :] * np.cos(2 * (ar - ph))
            Q = R[None, :] + F; Q[~np.isfinite(P)] = np.nan
            v, om = FJ.signs(a, Q, hs); V.append(v); O.append(om)
        V = np.mean(V, 0) * 100; lab = f'{kind} {d:g}' if d else kind
        out[f'{n} {lab}'] = dict(V=V.tolist(), oval=float(np.median(O)))
        L.append(f"{'':18s} {lab:16s} " + ' '.join(f'{x:3.0f}' for x in V) + f" | {np.median(O):6.0f}" + (f" | {d:g}" if d else ''))
    print('\n'.join(L[-11:]), flush=True)
open('lathe_finish.txt', 'w').write('\n'.join(L) + '\n'); json.dump(out, open('lathe_finish.json', 'w'), indent=1)
