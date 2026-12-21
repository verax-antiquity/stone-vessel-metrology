"""Full loss chain for the disc machine, settings -> stone (PV001, 8-disc fit below the lip).
Cutting model: vertical runs at 72 angles (jar indexed 5 deg between runs), tool driven by the disc sum.
Each loss is applied to every run; then three scores:
  absorbable  = mean error over angles (steady; an operator re-tunes it away after a test cut), rms um
  residual    = what is left after removing it (cannot be tuned away), rms um
  ripple      = fingerprint ripple of the median-over-angles outline (compare PV001 2.8 um)
  bump        = median over heights of max departure from an off-centre+oval fit round the jar (PV001 0.03 mm)
Losses:
  backlash b       : play in the follower; tool lags b/2 behind whenever radial motion reverses
  give c           : frame/arm deflection c um per mm of cut depth; depth = 0.3 mm + rough-cut stock noise sd 0.1 mm
  wear W           : tool shortens W um over the whole job (linear in run order); new runs cut proud
  stick-slip s     : follower jumps, sd s um, correlated over 0.5 mm
  heat T           : slow size drift, amplitude T um over the job (one cycle)
  polish sigma     : afterwards, outline smoothed over sigma mm along height and 10 deg round"""
import os, sys, json, io, contextlib, numpy as np
H = os.path.dirname(os.path.abspath(__file__)); os.environ['ZTOP'] = '-9'; sys.path.insert(0, H); sys.argv = ['x']
with contextlib.redirect_stdout(io.StringIO()): import cam_sum_fit as c
from scipy.ndimage import gaussian_filter1d, gaussian_filter
ns = {'__file__': H + '/../../analog/fingerprint.py'}; exec(open(ns['__file__']).read().split('def synth')[0], ns); metrics = ns['metrics']
p0 = np.array(json.load(open(H + '/cam_sum_fit_Vase_nolip.json'))['cos_8']['p']); n = (len(p0) - 1) // 3
z = np.arange(c.zz.min(), c.zz.max(), 0.25)
def cmd(z):
    r = np.full_like(z, p0[0])
    for i in range(n):
        t = np.clip((z - p0[2+3*i]) / np.exp(p0[3+3*i]), 0, 1); r += p0[1+3*i] * (0.5 - 0.5*np.cos(np.pi*t))
    return r
R0 = cmd(z); K = 72; th = np.radians(np.arange(K) * 5.0)
A = np.c_[np.ones(K), np.cos(th), np.sin(th), np.cos(2*th), np.sin(2*th)]
def play(x, b):
    y = np.empty_like(x); y[0] = x[0]
    for i in range(1, len(x)): y[i] = min(max(y[i-1], x[i] - b/2), x[i] + b/2)
    return y
def run(b=0, cg=0, W=0, s=0, T=0, pol=0, seed=0):
    g = np.random.default_rng(seed); M = np.empty((len(z), K))
    for k in range(K):
        r = play(R0, b/1000) if b else R0.copy()
        if cg:
            stock = 0.3 + gaussian_filter1d(g.normal(0, 0.1, len(z)), 8) * np.sqrt(8*2*np.pi**0.5)
            r = r + cg/1000 * stock                       # tool pushed out -> cuts proud
        if s: r = r + gaussian_filter1d(g.normal(0, 1, len(z)), 2) * np.sqrt(2*2*np.pi**0.5) * s/1000
        u = (k + z/z.max()) / K                          # job progress
        r = r + W/1000 * u + T/1000 * np.sin(2*np.pi*u)
        M[:, k] = r
    if pol: M = gaussian_filter(M, (pol/0.25, 10/5), mode=('nearest', 'wrap'))
    E = M - R0[:, None]; steady = E.mean(1)
    absorb = np.sqrt(np.mean(steady**2))*1000; resid = np.sqrt(np.mean((E - steady[:, None])**2))*1000
    rip = metrics(z, np.median(M, 1))[1]
    bump = np.median([np.max(np.abs(M[i] - A @ np.linalg.lstsq(A, M[i], rcond=None)[0])) for i in range(len(z))])
    return absorb, resid, rip, bump
L = ['loss                        steady(tunable) um  left um  ripple um  bump mm     (PV001 scan: ripple 2.8, bump 0.03)']
def row(lab, **k): a = run(**k); L.append(f'{lab:28s} {a[0]:8.1f} {a[1]:10.1f} {a[2]:9.1f} {a[3]:9.3f}'); print(L[-1], flush=True)
row('none (disc fit only)')
for b in (5, 20, 50): row(f'backlash {b} um', b=b)
for cg in (5, 20, 50): row(f'frame give {cg} um/mm depth', cg=cg)
for W in (10, 50, 200): row(f'tool wear {W} um per job', W=W)
for s in (2, 5, 10): row(f'follower stick-slip {s} um', s=s)
for T in (5, 20): row(f'heat drift {T} um', T=T)
row('realistic mix', b=20, cg=20, W=50, s=5, T=10)
row('realistic mix + polish 1 mm', b=20, cg=20, W=50, s=5, T=10, pol=1)
row('rough mix', b=50, cg=50, W=200, s=10, T=20)
row('rough mix + polish 1 mm', b=50, cg=50, W=200, s=10, T=20, pol=1)
open(H + '/loss_chain.txt', 'w').write(__doc__ + '\n' + '\n'.join(L) + '\n')
