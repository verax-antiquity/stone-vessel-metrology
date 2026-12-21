"""M4b: the settable machine. M4's pivot, index plate, slide and lap, but the template is replaced by radius bars.
The profile is fitted as a chain of n arcs (pivot_steps.fit). Each arc is drawn by a bar of length R swinging
from a pivot peg at (rc, zc); stops on the slide switch from one bar to the next. Errors:
  set_um   random error in each bar length and each peg position (how well a setting is made)
  play_um  random play at the bar pivot during each sweep
The arcs are drawn independently, so setting errors leave small steps at the joints; a short abrasive pass up
and down (blend_mm) smooths them. Then the same stops, reach error, pivot wobble and lap as M4.
Profile error is measured against the vessel's real profile, so it includes how well n arcs can match it."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import numpy as np, sys, json
sys.path.insert(0, _A + '/analog'); sys.path.insert(0, _A + '/machines')
from pivot_steps import fit, arcs
import machines as M
from scipy.ndimage import gaussian_filter1d

def bar_template(z, R_true, A, set_um, play_um, blend_mm, rng):
    out = np.full(len(z), np.nan)
    for a in A:
        k = (z >= a['z'][0] - 1e-6) & (z <= a['z'][1] + 1e-6)
        if not k.any() or not np.isfinite(a['R']): out[k & np.isnan(out)] = R_true[k & np.isnan(out)]; continue
        s = 1.0 if R_true[k].mean() > a['rc'] else -1.0
        rc = a['rc'] + rng.normal(0, set_um/1e3); zc = a['zc'] + rng.normal(0, set_um/1e3); Rb = a['R'] + rng.normal(0, set_um/1e3)
        r = rc + s * np.sqrt(np.maximum(Rb**2 - (z[k] - zc)**2, 0)) + rng.normal(0, play_um/1e3, k.sum())
        out[k] = r
    out = np.where(np.isnan(out), R_true, out)
    return out

def blended(z, R_true, A, set_um, play_um, blend_mm, rng):
    # the abrasive pass removes short steps and kinks, not the overall curvature: smooth only the departure
    # of the set-up from the ideal bars
    T0 = bar_template(z, R_true, A, 0, 0, 0, rng); T = bar_template(z, R_true, A, set_um, play_um, 0, rng)
    dz = np.mean(np.diff(z)); return T0 + (gaussian_filter1d(T - T0, blend_mm / dz) if blend_mm else T - T0)

def run(name, n=5, set_um=50, play_um=20, blend_mm=3, base=None, seed=0):
    rng = np.random.default_rng(seed); z, R = M.target(name)
    rms, p = fit(z, R, n); A = arcs(p, n)
    T = blended(z, R, A, set_um, play_um, blend_mm, rng)
    orig = M.target
    M.target = lambda nm, nz=120: (z, T)          # machine follows the bar-drawn template
    kw = dict(base or {}); kw['tmpl_um'] = 0
    m = M.machine(name, seed=seed, **kw); M.target = orig
    prof = np.std((T - R) - np.mean(T - R)) * 1e3     # template vs real profile (dominates profile error)
    return dict(arc_fit_um=rms*1e3, oval=m['oval'], oor=m['oor'], prof=float(np.hypot(prof, m['prof'])))

def main_bars():
    M4 = dict(stops=360, index_deg=0.1, reach_um=20, play_um=50, peg_oval_um=30, lap_grit_um=20)
    rows = []
    for v in sys.argv[1:]:
        print(f"\nvessel {v}:  M4b = M4 with radius bars instead of a template")
        print(f"  {'arcs':>4s} {'setting err um':>14s} {'bar play um':>11s} | {'arc fit':>7s} {'oval':>5s} {'oor':>5s} {'profile':>7s} (um)")
        for n, s, pl in [(5,20,10),(5,50,20),(5,100,20),(5,200,50),(6,50,20),(4,50,20)]:
            r = run(v, n, s, pl, base=M4); rows.append(dict(vessel=v, n=n, set_um=s, play_um=pl, **r))
            print(f"  {n:4d} {s:14d} {pl:11d} | {r['arc_fit_um']:7.1f} {r['oval']:5.0f} {r['oor']:5.0f} {r['prof']:7.1f}", flush=True)
    json.dump(rows, open(_A + '/machines/settable.json', 'w'), indent=1)

# ---- variant: tangent-linked bars. Each new bar's pivot slides along the previous bar's line, so arcs always
# join smoothly (no steps); only the bar lengths carry setting error. Drawn as a chain from the base up.
from profile_fits import arc_chain
from scipy.interpolate import interp1d
def linked_template(z, R, p, n, set_um, rng):
    q = np.array(p, float)
    for i in range(n):
        k = q[3 + 2*i]
        if abs(k) > 1e-9: q[3 + 2*i] = 1.0 / (1.0/k + np.sign(k) * rng.normal(0, set_um/1e3))
    c = arc_chain(q, n); c0 = arc_chain(np.array(p, float), n)
    f = lambda cc: interp1d(cc[:, 1], cc[:, 0], bounds_error=False, fill_value='extrapolate')(z)
    return R + (f(c) - f(c0))

def run_linked(name, n=5, set_um=50, base=None, seed=0):
    rng = np.random.default_rng(seed); z, R = M.target(name); rms, p = fit(z, R, n)
    T = linked_template(z, R, p, n, set_um, rng)
    prof = np.std((T - R) - np.mean(T - R)) * 1e3
    # a fixed vertical offset of the whole template is a size change, not a shape error: also remove the best line
    d = T - R; d2 = d - np.polyval(np.polyfit(z, d, 1), z)
    return dict(arc_fit_um=rms*1e3, prof=prof, prof_after_size_and_tilt=np.std(d2)*1e3)

def main_linked():
    print("\nTangent-linked bars (no steps; error only in bar lengths), profile error from the setting alone (um):")
    for v in sys.argv[1:]:
        for s in (20, 50, 100, 200):
            r = [run_linked(v, 5, s, seed=k) for k in range(5)]
            print(f"  {v:12s} bar-length err {s:4d} um | profile {np.median([x['prof'] for x in r]):6.1f}"
                  f"   after removing size/tilt {np.median([x['prof_after_size_and_tilt'] for x in r]):6.1f}", flush=True)

if __name__ == '__main__':
    if sys.argv[1] == '--linked': sys.argv.pop(1); main_linked()
    else: main_bars()
