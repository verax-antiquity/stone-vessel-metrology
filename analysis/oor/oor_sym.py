import sys as _sys; _sys.path.insert(0, __import__("os").path.abspath(__file__).rsplit("/analysis/", 1)[0].rsplit("/pipeline/", 1)[0].rsplit("/stonevessel/", 1)[0])
from stonevessel.paths import WORK
import json, numpy as np
D = json.load(open(WORK + '/oor_an.json'))
K = 6
def gaps(a):
    a = np.sort(np.degrees(np.array(a)) % 360); d = np.diff(np.r_[a, a[0] + 360])
    return [((a[i] + d[i]/2) % 360, d[i]) for i in range(len(a)) if d[i] >= 40]
pairs = {'UC14996-hi-pub','UC14996-lo-pub','UC15603-hi-pub','UC15603-lo-pub','UC15604-hi-pub','UC15604-lo-pub','UC15606-hi-pub','UC15606-lo-pub','Vase-5','vase-5-WM'}
print(f"{'jar':20s} oval um  long-axis deg | handle gaps (centre/width) | long axis vs handle line | k3 k4 k5 k6 um | 180deg-symmetric share | mirror-symmetric share")
out = {}
for n, d in D.items():
    a = np.array(d['a']); p = np.array(d['pat'])
    M = np.c_[[np.ones_like(a)] + sum([[np.cos(k*a), np.sin(k*a)] for k in range(1, K+1)], [])].T
    c = np.linalg.lstsq(M, p, rcond=None)[0]; C = c[1::2] + 1j*c[2::2]       # C[k-1]: rho part = Re(conj(C) e^{ik phi})
    amp = np.abs(C) * 1e3
    th2 = np.angle(C[1]) / 2                                                   # oval long axis (rad)
    # rotate so long axis at 0, then even (mirror about long axis) vs odd parts
    Cr = C * np.exp(-1j * np.arange(1, K+1) * th2)
    e = sum(Cr[k-1].real**2 for k in range(2, K+1)); o = sum(Cr[k-1].imag**2 for k in range(2, K+1))
    ev = sum(amp[k-1]**2 for k in (2, 4, 6)); od = sum(amp[k-1]**2 for k in (3, 5))
    g = gaps(a); hline = None
    big = [x for x in g if 40 <= x[1] <= 140]
    if len(big) == 2 and abs(((big[0][0] - big[1][0]) % 360) - 180) < 30:
        hline = (big[0][0] + ((big[1][0] - big[0][0] - 180 + 180) % 360 - 180) / 2) % 180
    rel = None if hline is None else abs(((np.degrees(th2) - hline + 90) % 180) - 90)
    out[n] = dict(oval=amp[1], axis=np.degrees(th2) % 180, hline=hline, rel=rel, sym180=ev/(ev+od), mirror=e/(e+o))
    gs = ' '.join(f"{x[0]:.0f}/{x[1]:.0f}" for x in g)
    print(f"{n:20s} {amp[1]:6.0f}  {np.degrees(th2)%180:5.0f} | {gs:22s} | {'-' if rel is None else f'{rel:3.0f} deg':8s} | {amp[2]:4.0f} {amp[3]:4.0f} {amp[4]:4.0f} {amp[5]:4.0f} | {ev/(ev+od):.2f} | {e/(e+o):.2f}")
real = [v for k, v in out.items() if not k.startswith(('SYN','MASK')) and v['rel'] is not None and k not in ('UC14996-lo-pub','UC15603-lo-pub','UC15604-lo-pub','UC15606-lo-pub','vase-5-WM')]
r = np.array([v['rel'] for v in real]); print(f"\njars with two handle gaps: {len(r)}; oval long axis vs handle line, deg: {np.round(np.sort(r)).astype(int).tolist()}")
print(f"  within 20 deg of the handle line: {(r<20).sum()}, within 20 deg of across: {(r>70).sum()}, between: {((r>=20)&(r<=70)).sum()}  (random: 22%/22%/56%)")
