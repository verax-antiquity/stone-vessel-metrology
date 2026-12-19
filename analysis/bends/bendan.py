import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, glob, numpy as np
from numpy.polynomial import legendre as L
D = {}
for f in glob.glob(WORK + '/bf_a?.json')+glob.glob(WORK + '/bj/*.json'): D.update(json.load(open(f)))
t = np.linspace(-1, 1, 101); Z = {}
print(f"{'jar':22s} rms  P2  P3  P4+ (power %)  flat(minor/major)  peak@height")
for n, d in sorted(D.items()):
    z = np.array(d['z']); w = np.array(d['x']) + 1j*np.array(d['y'])
    tt = 2*(z-z.min())/(np.ptp(z))-1
    c = L.legfit(tt, w, 8); p = np.abs(c)**2 * 2/(2*np.arange(9)+1); p[:2] = 0; p /= p.sum()
    wr = np.interp(t, tt, w.real) + 1j*np.interp(t, tt, w.imag); Z[n] = wr
    ev = np.linalg.eigvalsh(np.cov(np.c_[wr.real, wr.imag].T)); fl = np.sqrt(ev[0]/ev[1])
    pk = (t[np.argmax(np.abs(wr))]+1)/2
    print(f"{n:22s} {np.sqrt(np.mean(np.abs(w)**2)):4.0f} {100*p[2]:3.0f} {100*p[3]:3.0f} {100*p[4:].sum():3.0f}   {fl:4.2f}   {pk:4.2f}")
def sim(a, b): return abs(np.vdot(a, b))/np.linalg.norm(a)/np.linalg.norm(b)
for a, b in [('UC15603-hi-pub','UC15603-lo-pub'),('UC15604-hi-pub','UC15604-lo-pub'),('UC15606-hi-pub','UC15606-lo-pub'),('UC14996-hi-pub','UC14996-lo-pub'),('Vase-5','vase-5-WM')]:
    if a in Z and b in Z: print('pair', a, b, f"{sim(Z[a],Z[b]):.2f}")
real = [n for n in Z if not n.startswith(('SYN','MASK')) and not n.endswith('-pub') and n!='vase-5-WM']
syn = [n for n in Z if n.startswith(('SYN','MASK'))]
def ms(g):
    v = [sim(Z[a],Z[b]) for i,a in enumerate(g) for b in g[i+1:]]; return np.mean(v), len(v)
print('mean similarity real-real %.2f (n %d)' % ms(real)); print('mean similarity control-control %.2f (n %d)' % ms(syn))
rng = np.random.default_rng(0); rv = [sim(rng.normal(size=101)+1j*rng.normal(size=101), rng.normal(size=101)+1j*rng.normal(size=101)) for _ in range(500)]
