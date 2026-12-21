"""Same loss chain as cams/loss_chain.py, run on the batten (P5) and arc-knob (P6b) machines, PV001 below the lip.
Commanded outline = the scan outline (each machine's own fit error is reported separately in its FINDINGS).
Shared losses as for the discs, plus what is special to each machine:
  P5 batten + 4:1 pantograph: joint play and follower stick-slip at the template are divided by 4 at the tool;
     strip creep: the bent strip relaxes during the job, outline flattens by C um x (local curvature / max) x job progress.
  P6b arc knobs: at each of n arc joins the hand-over from one arm to the next lands with a fresh error each run,
     sd h um, faded over 2 mm either side (the join cannot be re-tuned because it differs every run).
  P4 discs repeated for comparison (no special term)."""
import os, sys, json, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, H + '/cams'); os.chdir(H + '/cams')
src = open('loss_chain.py').read().split("L = [")[0]; __file__ = H + '/cams/loss_chain.py'
exec(src); H = os.path.dirname(H)
O = c.O[np.argsort(c.O[:, 1])]; RS = np.interp(z, O[:, 1], O[:, 0])
kap = np.abs(np.gradient(np.gradient(RS, z), z)); kap = gaussian_filter1d(kap, 8); kap /= kap.max()
nA = json.load(open(H + '/arcknob/pivot_sim.json'))['Vase']['n']; joins = np.linspace(z.min(), z.max(), nA + 1)[1:-1]
def go(R, b=0, cg=0, W=0, s=0, T=0, pol=0, C=0, h=0, seed=0):
    g = np.random.default_rng(seed); M = np.empty((len(z), K))
    for k in range(K):
        r = play(R, b/1000) if b else R.copy()
        if cg: r = r + cg/1000 * (0.3 + gaussian_filter1d(g.normal(0, 0.1, len(z)), 8) * np.sqrt(8*2*np.pi**0.5))
        if s: r = r + gaussian_filter1d(g.normal(0, 1, len(z)), 2) * np.sqrt(2*2*np.pi**0.5) * s/1000
        u = (k + z/z.max()) / K
        r = r + W/1000*u + T/1000*np.sin(2*np.pi*u) - C/1000*kap*u
        for j in joins:
            if h: r = r + g.normal(0, h/1000) * np.clip(1 - np.abs(z - j)/2, 0, 1)
        M[:, k] = r
    if pol: M = gaussian_filter(M, (pol/0.25, 2), mode=('nearest', 'wrap'))
    E = M - R[:, None]; st = E.mean(1)
    bump = np.median([np.max(np.abs(M[i] - A @ np.linalg.lstsq(A, M[i], rcond=None)[0])) for i in range(len(z))])
    return np.sqrt(np.mean(st**2))*1000, np.sqrt(np.mean((E - st[:, None])**2))*1000, bump
mix = dict(b=20, cg=20, W=50, s=5, T=10); rough = dict(b=50, cg=50, W=200, s=10, T=20)
L = ['machine / case                          steady um  left um  bump mm   (PV001 scan bump 0.03)']
def row(lab, **k): a = go(RS, **k); L.append(f'{lab:38s} {a[0]:8.1f} {a[1]:8.1f} {a[2]:8.3f}'); print(L[-1], flush=True)
row('P4 discs  realistic', **mix); row('P4 discs  rough', **rough)
q = lambda d: dict(d, b=d['b']/4, s=d['s']/4)
for C in (0, 20, 100): row(f'P5 batten realistic, creep {C} um', C=C, **q(mix))
row('P5 batten rough, creep 100 um', C=100, **q(rough))
for h in (0, 5, 10, 20, 50): row(f'P6b arc knobs realistic, hand-over {h} um', h=h, **mix)
row('P6b arc knobs rough, hand-over 20 um', h=20, **rough)
row('P6b realistic, hand-over 20 um + polish', h=20, pol=1, **mix)
open(H + '/loss_chain_all.txt', 'w').write(__doc__ + '\n' + '\n'.join(L) + '\n')
