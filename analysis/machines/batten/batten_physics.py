"""Batten physics. (1) A real strip through pegs is an elastica: least bending energy (sum of curvature^2 x length),
length free to slide through the pegs. Solved by discrete energy minimisation, compared with the scan.
(2) Peg placement error. (3) How tight it must bend: smallest radius of curvature on each outline, and the strip
thickness that survives it (surface strain t/2R below the elastic limit), at full size and on a 4:1 pantograph."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, sys, numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
def load(name):
    O=np.array(json.load(open(f'{_A}/wholeprofile/analyse_{name}.json'))['ref'])
    if O[0,1]>O[-1,1]: O=O[::-1]
    if name!='Vase': O=O[(O[:,1]>O[:,1].min()+1.0)&(O[:,1]<O[:,1].max()-0.3)]
    return O
def pegs(O,n):
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(O,axis=0).T))]
    k=gaussian_filter1d(np.abs(np.gradient(np.unwrap(np.arctan2(*np.gradient(O,axis=0).T[::-1])))),5)
    bend=np.r_[0,np.cumsum((k[1:]+k[:-1])/2)]; w=0.5*s/s[-1]+0.5*bend/bend[-1]
    return np.unique(np.searchsorted(w,np.linspace(0,1,n)).clip(0,len(O)-1)), s
def elastica(P,K=8,init=None):
    """Strip through peg points P (in order). K free points per span. Minimise sum(turn^2/ds) with soft equal spacing."""
    n=len(P); spans=n-1
    if init is None:
        init=np.vstack([P[i]+(P[i+1]-P[i])*(j/(K+1)) for i in range(spans) for j in range(1,K+1)])
    def full(x):
        X=x.reshape(-1,2); out=[]
        for i in range(spans): out.append(P[i:i+1]); out.append(X[i*K:(i+1)*K])
        out.append(P[-1:]); return np.vstack(out)
    def res(x):
        C=full(x); d=np.diff(C,axis=0); L=np.hypot(*d.T); a=np.arctan2(d[:,1],d[:,0]); t=np.angle(np.exp(1j*np.diff(a)))
        ds=(L[1:]+L[:-1])/2; bendr=t/np.sqrt(ds)
        sp=[]; 
        for i in range(spans):
            Li=L[i*(K+1):(i+1)*(K+1)]; sp.append((Li-Li.mean())/np.sqrt(Li.mean())*3)
        return np.r_[bendr,np.concatenate(sp)]
    x=least_squares(res,init.ravel(),x_scale=0.1,max_nfev=300).x
    return full(x)
def dense(C,m=20):
    return np.vstack([C[i]+(C[i+1]-C[i])*j/m for i in range(len(C)-1) for j in range(m)]+[C[-1:]])
SPL=lambda P,s: CubicSpline(s,P,bc_type='natural')
lines=['Batten physics (pegs placed on the scan outline, more where it bends).','']
lines.append('(1) Real strip (elastica, sliding through pegs) vs ideal spline, rms/max um:')
res={}
for name in ['Vase','Vase-2','Vase-3','Vase-5','Vase-1']:
    O=load(name); T=cKDTree(O); row=[]
    for n in (30,40):
        idx,s=pegs(O,n); P=O[idx]
        C=elastica(P,K=16); d,_=cKDTree(dense(C)).query(O)
        Cs=SPL(P,s[idx])(np.linspace(s[idx][0],s[idx][-1],20000)); ds_,_=cKDTree(Cs).query(O)
        row.append(f'{n} pegs: strip {np.sqrt(np.mean(d**2))*1000:.0f}/{d.max()*1000:.0f}, spline {np.sqrt(np.mean(ds_**2))*1000:.0f}/{ds_.max()*1000:.0f}')
        res[(name,n)]=(P,C)
    lines.append(f'  {name:7s} '+' | '.join(row)); print(lines[-1],flush=True)
lines+=['','(2) Peg placement error (40 pegs, strip), rms/max um, mean of 5 trials; full size and on a 4:1 pantograph (error / 4):']
rng=np.random.default_rng(0)
for name in ['Vase','Vase-5','Vase-3']:
    O=load(name); P0,C0=res[(name,40)]; row=[]
    for sig in (0.02,0.05,0.1):
        e=[];m=[]
        for k in range(5):
            P=P0+rng.normal(0,sig,P0.shape); C=elastica(P,K=16); d,_=cKDTree(dense(C)).query(O); e.append(np.sqrt(np.mean(d**2))); m.append(d.max())
        row.append(f'sd {sig*1000:.0f} um: {np.mean(e)*1000:.0f}/{np.mean(m)*1000:.0f}')
    lines.append(f'  {name:7s} '+' | '.join(row)+'   (pantograph: peg sd x4 for the same tool error)'); print(lines[-1],flush=True)
lines+=['','(3) Tightest bends and strip thickness (elastic limit: bronze 0.3%, seasoned wood 0.8%):']
for name in ['Vase','Vase-1','Vase-2','Vase-3','Vase-5']:
    O=load(name); s=np.r_[0,np.cumsum(np.hypot(*np.diff(O,axis=0).T))]; ss=np.linspace(0,s[-1],4000)
    X=gaussian_filter1d(np.interp(ss,s,O[:,0]),4); Y=gaussian_filter1d(np.interp(ss,s,O[:,1]),4)
    dx,dy=np.gradient(X,ss),np.gradient(Y,ss); ddx,ddy=np.gradient(dx,ss),np.gradient(dy,ss)
    k=np.abs(dx*ddy-dy*ddx)/(dx**2+dy**2)**1.5; Rmin=1/k.max(); zR=Y[k.argmax()]
    t=lambda R,eps: 2*R*eps
    lines.append(f'  {name:7s} tightest radius {Rmin:5.2f} mm (z {zR:.1f}); max strip thickness: full size bronze {t(Rmin,.003)*1000:.0f} um, wood {t(Rmin,.008)*1000:.0f} um; 4:1 pantograph bronze {t(4*Rmin,.003)*1000:.0f} um, wood {t(4*Rmin,.008)*1000:.0f} um')
    print(lines[-1],flush=True)
open('batten_physics.txt','w').write('\n'.join(lines)+'\n')
