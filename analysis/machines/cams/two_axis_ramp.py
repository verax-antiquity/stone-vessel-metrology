"""Height axis refit for a buildable machine: z(t) = z0 + k*t (steady rise geared to the master)
+ N raised-cosine cam steps with t0 inside the run. The free two_axis_fit put a 319 mm 'step' outside the run
to fake a ramp; this replaces it with a real ramp. The radius axis is kept from two_axis_fit (12 inputs).
Error = normal distance of the (r,z) model curve to the scan outline."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
H=_A + '/machines/cams/'
O=np.array(json.load(open(_A + '/wholeprofile/analyse_Vase.json'))['ref'])
s=np.r_[0,np.cumsum(np.hypot(*np.diff(O,axis=0).T))]; L=s[-1]
tt=np.linspace(0,L,8000)
def steps(p,t,n,off):
    y=np.zeros_like(t)
    for i in range(n):
        a,t0,lw=p[off+3*i:off+3*i+3]; u=np.clip((t-t0)/np.exp(lw),0,1); y+=a*(0.5-0.5*np.cos(np.pi*u))
    return y
pr=json.load(open(H+'two_axis_fit.json'))['12']['r']
def rmod(t): return pr[0]+steps(pr,t,12,1)
zs=np.interp(tt,s,O[:,1]); tree=cKDTree(O)
out={}; lines=['Height axis = steady ramp + N cam steps (radius axis: 12 inputs from two_axis_fit).']
for n in (8,12):
    best=None
    for seed in range(5):
        rng=np.random.default_rng(seed)
        k0,z00=np.polyfit(tt,zs,1); res=zs-(z00+k0*tt)
        t0s=np.sort(rng.uniform(0,L,n))
        p0=[z00,k0]+sum([[0.0,t,np.log(rng.uniform(5,30))] for t in t0s],[])
        lo=[-1e3,-5]+[-40,0,np.log(2)]*n; hi=[1e3,5]+[40,L,np.log(L)]*n
        f=lambda p: np.interp(s, tt, p[0]+p[1]*tt+steps(p,tt,n,2))-O[:,1]
        q=least_squares(f,np.clip(p0,lo,hi),bounds=(lo,hi)).x
        zm=q[0]+q[1]*tt+steps(q,tt,n,2); d,_=tree.query(np.c_[rmod(tt),zm])
        d2,_=cKDTree(np.c_[rmod(tt),zm]).query(O); e=np.sqrt(np.mean(d2**2))*1000
        if best is None or e<best[0]: best=(e,q,d2.max()*1000)
    e,q,mx=best
    out[str(n)]=dict(z=list(map(float,q)),rms_um=e,max_um=mx)
    lines.append(f'N={n:2d}: rise {q[1]:.3f} mm per mm of master; rms {e:5.1f} um, max {mx:5.0f} um; '
                 f'largest step {max(abs(q[2::3])):.1f} mm')
json.dump(out,open(H+'two_axis_ramp.json','w')); open(H+'two_axis_ramp.txt','w').write('\n'.join(lines)+'\n'); print('\n'.join(lines))
