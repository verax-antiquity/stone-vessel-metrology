"""How sure are we of the oval? Per scan: oval size (median over height slices), its direction measured from the
handle line (frame-independent), how steady that direction is up the jar (1 = same at every height), and
self-symmetry. Compared between repeat scans of the same jar, and against synthetic perfectly round jars made
with each scan's own noise, gaps and handle cut-outs (SYN-*), which show the false oval the method produces."""
import json, sys, numpy as np
S = sys.argv[1]
def ov(n):
    d = json.load(open(f'{S}/oor/{n}.json')); a = np.array(d['ang']); P = np.array(d['P'], float)
    if P.shape[0] != len(a): P = P.T
    g = np.diff(np.r_[a, a[0] + 2*np.pi]); hs = [(a[i] + g[i]/2) % (2*np.pi) for i in np.where(g > np.radians(30))[0]]
    M = np.c_[np.ones_like(a), np.cos(a), np.sin(a), np.cos(2*a), np.sin(2*a), np.cos(3*a), np.sin(3*a)]
    C = np.linalg.lstsq(M, P, rcond=None)[0]
    amp = np.hypot(C[3], C[4]) * 1e3; ph = np.arctan2(C[4], C[3]) / 2            # direction of the long axis
    k3 = np.hypot(C[5], C[6]) * 1e3
    h = hs[0] if hs else 0.0
    rel = np.degrees((ph - h)) % 180                                            # long axis angle from the handle line
    steady = abs(np.mean(np.exp(2j * np.radians(rel))))
    mrel = np.degrees(np.angle(np.mean(np.exp(2j * np.radians(rel)))) / 2) % 180
    return np.median(amp), np.percentile(amp, 25), np.percentile(amp, 75), mrel, steady, np.median(k3 / amp)
groups = [('UC5408A', ['UC5408A-lo', 'UC5408A-lo-pub', 'UC5408A-hi-pub']),
          ('UC15607', ['UC15607-hi-30deg-pub', 'UC15607-lo-30deg-pub', 'UC15607-lo-30deg']),
          ('UC4356', ['UC4356-hi', 'UC4356-hi-pub', 'UC4356-lo-30deg-pub']),
          ('UC15626', ['UC15626-hi-pub', 'UC15626-lo-pubF', 'UC15626-lo-30deg']),
          ('UC4354', ['UC4354-lo', 'UC4354-lo-pub', 'UC4354-hi-pub']),
          ('UC15603', ['UC15603-lo-pub', 'UC15603-hi-pub']), ('UC15604', ['UC15604-lo-pub', 'UC15604-hi-pub']),
          ('UC15606', ['UC15606-lo-pub', 'UC15606-hi-pub']), ('UC14996', ['UC14996-lo-pub', 'UC14996-hi-pub']),
          ('Vase-5', ['Vase-5', 'vase-5-WM']), ('singles', ['UC6226-lo', 'UC4978-lo', 'UC15658-lo', 'UC5607-lo', 'Vase']),
          ('synthetic round', ['SYN-UC14996-lo', 'SYN-UC15603-lo', 'SYN-UC15606-lo', 'SYN-UC15658-lo', 'SYN-UC19201', 'SYN-UC4356-hi', 'SYN-UC6347', 'SYN-Vase-5', 'SYN-Vase'])]
print("scan                    oval um (25-75%)      long axis from handle  steady  k3/oval")
for g, ns in groups:
    print(f"-- {g}")
    for n in ns:
        try: a, lo, hi, rel, st, k = ov(n)
        except Exception as e: print(f"   {n:22s} missing"); continue
        print(f"   {n:22s} {a:6.0f} ({lo:5.0f}-{hi:5.0f})      {rel:5.0f} deg          {st:.2f}    {k:.2f}")
