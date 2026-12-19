"""Grid search over vertical-pass geometry to see what kind of tool action fits each real jar.
Parameters: tool half-width w (deg), centre offset c from handle (deg), asymmetry, height law
(full height following the bulge vs stopping under the handle). Amplitude scaled to the real oval.
Score: squared normalised differences on k4/oval, oval angle, flank asym, corrW, fade."""
import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import ANALYSIS
import sys, json, numpy as np
sys.path.insert(0, ANALYSIS + '/machine')
from flankpass import load, measure, sd, S
rng = np.random.default_rng(5)

def field(a, z, hs, R, zh, w, c, asym, full, D0=1.0):
    F = np.zeros((len(a), len(z)))
    bulge = np.clip((R - R.min()) / (R.max() - R.min()), 0, 1)
    zf = np.ones_like(z) if full else np.clip((zh - z) / 5.0, 0, 1)
    for h in hs:
        sides = [(0, 1.0)] if c == 0 else [(+1, 1.0), (-1, 1 / asym)]
        for s, g in sides:
            ww = np.cos(np.clip(sd(a, h + s * c) / w, -1, 1) * np.pi / 2) ** 2
            F -= D0 * g * ww[:, None] * (bulge * zf)[None, :]
    return F

def score(r, m):
    return (((m['k4_um'] / m['oval_um']) - (r['k4_um'] / r['oval_um'])) / 0.1) ** 2 + ((m['oval_ang'] - r['oval_ang']) / 10) ** 2 \
        + ((np.log(m['asym']) - np.log(r['asym'])) / 0.3) ** 2 + ((m['corrW'] - r['corrW']) / 0.2) ** 2 \
        + ((np.nan_to_num(m['fade']) - np.nan_to_num(r['fade'])) / 0.15) ** 2

if __name__ == '__main__':
  jars = sys.argv[1:] or ['UC5408A-lo', 'UC15607-lo-30deg', 'UC4356-hi', 'UC6226-lo']
  for n in jars:
      a, P, z, hs = load(n); zh = json.load(open(f'{S}/feat/{n}.json'))['handle_z'] - 4; R = np.nanmean(P, 0)
      r = measure(a, P, z, hs, zh); res = []
      for w in (30, 45, 60, 75, 90, 110):
          for c in (0, 20, 40, 60):
              for asym in ((1.0,) if c == 0 else (1.0, 1.5, 2.5, 4.0)):
                  for full in (0, 1):
                      F = field(a, z, hs, R, zh, w, c, asym, full)
                      Q0 = R[None, :] + F; Q0[~np.isfinite(P)] = np.nan
                      m0 = measure(a, Q0, z, hs, zh); k = r['oval_um'] / max(m0['oval_um'], 1e-6)
                      Q = R[None, :] + F * k + rng.normal(0, 0.010, F.shape); Q[~np.isfinite(P)] = np.nan
                      m = measure(a, Q, z, hs, zh)
                      res.append((score(r, m), w, c, asym, full, k, m))
      res.sort(key=lambda t: t[0])
      print(f"{n}: real k4/oval {r['k4_um']/r['oval_um']:.2f} ang {r['oval_ang']:.0f} asym {r['asym']:.2f} corrW {r['corrW']:.2f} fade {r['fade']:.2f}")
      for s, w, c, asym, full, k, m in res[:4]:
          print(f"   score {s:6.1f}  half-width {w:3d}  offset {c:2d}  asym {asym:.1f}  {'full-height' if full else 'stops@handle'}  depth {k*1e3:5.0f} um | "
                f"k4/oval {m['k4_um']/m['oval_um']:.2f} ang {m['oval_ang']:.0f} asym {m['asym']:.2f} corrW {m['corrW']:.2f} fade {m['fade']:.2f}")
      print()
