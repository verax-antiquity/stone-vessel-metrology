"""A ladder of simple machines, simulated in 3D and measured like the scans.
Every machine: the blank turns on a vertical pivot to a number of stops; at each stop a tool on a guide that
follows a profile template is run up and down (vertical working, the user's hypothesis). Options added step
by step. The intended shape is the real smoothed profile of a scanned vessel.

Error sources (all things an ancient workshop would have):
  stops        number of marks / holes on the turntable rim
  index_deg    random error in setting each stop
  reach_um     random error of where the tool stops at each stop (template wear, tool pressure, bedding)
  play_um      random sideways play of the pivot at each stop
  peg_oval_um  2-per-turn wobble: an oval pivot or a work clamp gripping two opposite points (the handles)
               shifts the work towards the tool twice a turn -> oval locked to the clamp/handles
  tmpl_um      smooth error in the profile template (gives profile error; reduced by a pantograph ratio)
  lap_grit_um  0 = no lap. Else a long rotary lap (lap_sim.py) with this grit run after shaping, on the
               same pivot, so its 2-per-turn wobble is copied into the work
Measured: oval p-p (2-lobe), out-of-round p-p (after removing centre offset), profile rms vs intended, in um."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import numpy as np, json, sys
sys.path.insert(0, _A + '/analog'); from profile_fits import profile
from scipy.interpolate import UnivariateSpline
NT = 360; th = np.linspace(0, 2*np.pi, NT, endpoint=False)

def target(name, nz=120):
    z, r = profile(name); s = UnivariateSpline(z, r, s=len(z) * (0.01)**2)
    zz = np.linspace(z[0] + 2, z[-1] - 2, nz); return zz, s(zz)

def lap(surf, grit, strokes=6000, span=120, play=0.05, cut=0.002, rng=None, peg=0.0):
    w = int(NT * span / 360)
    for _ in range(strokes):
        i0 = rng.integers(NT); idx = (i0 + np.arange(w)) % NT
        e = play * np.sqrt(rng.random()); ph = rng.uniform(0, 2*np.pi)
        # the lap is held at a fixed place in the frame and fed in slowly, so it cuts to an absolute level.
        # A point at angle t reaches the lap when the work has turned by -t; the pivot wobble then moves it
        # towards the lap by peg/2*cos(2t), so the wobble is copied into the work as an oval.
        wob = peg / 2 * np.cos(2 * th)[:, None]
        level = (surf + wob).max(0) - grit
        reff = surf[idx] + wob[idx] + e * np.cos(th[idx] - ph)[:, None]
        ex = reff - level[None, :]
        surf[idx] -= np.clip(ex, 0, cut) * (ex > 0)
    return surf

def machine(name, stops=360, index_deg=0.0, reach_um=0, play_um=0, peg_oval_um=0, tmpl_um=0, tool_w=20,
            lap_grit_um=0, seed=0):
    rng = np.random.default_rng(seed); z, R = target(name)
    tmpl = R + tmpl_um / 1e3 * np.interp(z, np.linspace(z[0], z[-1], 6), rng.normal(0, 1, 6))
    surf = np.full((NT, len(z)), 1e9); half = np.arcsin(min(tool_w / 2 / R.max(), 1))
    for k in range(stops):
        phi = 2*np.pi*k/stops + np.radians(rng.normal(0, index_deg))
        shift = peg_oval_um/1e3/2 * np.cos(2*phi) + play_um/1e3 * np.sqrt(rng.random()) * np.cos(rng.uniform(0, 2*np.pi))
        reach = tmpl - shift + rng.normal(0, reach_um / 1e3)
        d = np.abs((th - phi + np.pi) % (2*np.pi) - np.pi); f = d <= half
        surf[f] = np.minimum(surf[f], reach[None, :] / np.cos(d[f])[:, None])
    if lap_grit_um: surf = lap(surf, lap_grit_um / 1e3, rng=rng, peg=peg_oval_um / 1e3)
    X = np.c_[np.ones(NT), np.cos(th), np.sin(th), np.cos(2*th), np.sin(2*th)]
    c = np.linalg.lstsq(X, surf, rcond=None)[0]
    oval = np.median(2 * np.hypot(c[3], c[4])) * 1e3
    res = surf - X[:, :3] @ c[:3]; oor = np.median(np.ptp(res, 0)) * 1e3
    prof = np.median(surf, 0); prof_rms = np.std((prof - R) - np.mean(prof - R)) * 1e3
    return dict(oval=oval, oor=oor, prof=prof_rms)

LADDER = [
 ('M1 turntable on a wooden peg, 36 marks, hand-held template', dict(stops=36, index_deg=1.0, reach_um=150, play_um=300, peg_oval_um=300, tmpl_um=200)),
 ('M2 + stone pivot in worn-in socket, 120 marks',              dict(stops=120, index_deg=0.3, reach_um=60, play_um=100, peg_oval_um=150, tmpl_um=100)),
 ('M3 + 360-hole index plate, guided slide',                    dict(stops=360, index_deg=0.1, reach_um=20, play_um=50, peg_oval_um=30, tmpl_um=50)),
 ('M4 = M3 + rotary lap, 20 um grit',                           dict(stops=360, index_deg=0.1, reach_um=20, play_um=50, peg_oval_um=30, tmpl_um=50, lap_grit_um=20)),
 ('M5 = M3 + 1:5 pantograph template + lap, 5 um grit',         dict(stops=360, index_deg=0.1, reach_um=20, play_um=50, peg_oval_um=30, tmpl_um=10, lap_grit_um=5)),
 ('M5 with a better pivot (10 um oval)',                         dict(stops=360, index_deg=0.1, reach_um=20, play_um=50, peg_oval_um=10, tmpl_um=10, lap_grit_um=5)),
]
if __name__ == '__main__':
    out = {}
    for vessel in sys.argv[1:]:
        print(f"\nvessel profile: {vessel}"); print(f"  {'machine':58s} {'oval':>6s} {'oor':>6s} {'profile':>8s}  (um)")
        for lbl, kw in LADDER:
            m = machine(vessel, **kw); out[f'{vessel}|{lbl}'] = m
            print(f"  {lbl:58s} {m['oval']:6.0f} {m['oor']:6.0f} {m['prof']:8.1f}", flush=True)
    json.dump(out, open(_A + '/machines/machines.json', 'w'), indent=1)
    print("\nTargets: UnchartedX oval 11-38 (median 14), oor 10-40, profile residual ~16-20 (scanner floor 6-15)."
          "\n         Petrie oval 70-900, oor 90-530 (handle dips are finishing, not modelled here).")
