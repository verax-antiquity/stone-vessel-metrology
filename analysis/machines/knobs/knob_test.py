"""Feature-knob test: how few settings reproduce each UnchartedX outline?
Model A, arc knobs: the outline is K arcs (curvature levels) in a row. Each arc has a curvature knob and a length knob.
  A0: arcs meet with a sudden change of curvature (pure arc chain, slopes match).
  A1: the machine eases from one arc to the next over a blend of length w (curvature ramps linearly), one shared w.
  A2: a blend length per join.
  If A1/A2 with few K matches a many-arc fit, the small arcs seen before are joins, not settings.
Model B, batten knobs: a strip through N feature points (free positions) with set end slopes.
Score: rms / max normal distance (um). Settings counted as knobs an operator would set."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, sys, numpy as np
from scipy.optimize import least_squares
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
H=_A + '/wholeprofile/'
def load(name):
    O=np.array(json.load(open(H+f'analyse_{name}.json'))['ref'])
    if O[0,1]>O[-1,1]: O=O[::-1]
    if name!='Vase': O=O[(O[:,1]>O[:,1].min()+1.0)&(O[:,1]<O[:,1].max()-0.3)]
    return O
def kappa(s,K,br,w):  # piecewise-constant curvature with linear ramps of width w centred on breaks
    k=np.full_like(s,K[0])
    for j,b in enumerate(br):
        ww=max(w[j],1e-3); t=np.clip((s-(b-ww/2))/ww,0,1); k=k+(K[j+1]-K[j])*t
    return k
def curve(p,m,nK,mode):
    x0,z0,th0=p[:3]; K=p[3:3+nK]; Ls=np.exp(p[3+nK:3+2*nK]); br=np.cumsum(Ls)[:-1]; L=Ls.sum()
    w=np.zeros(nK-1) if mode==0 else (np.full(nK-1,np.exp(p[3+2*nK])) if mode==1 else np.exp(p[3+2*nK:3+3*nK-1]))
    s=np.linspace(0,L,m); k=kappa(s,K,br,w); ds=L/(m-1); th=th0+np.r_[0,np.cumsum((k[1:]+k[:-1])/2*ds)]
    return np.c_[x0+np.r_[0,np.cumsum((np.cos(th[1:])+np.cos(th[:-1]))/2*ds)],z0+np.r_[0,np.cumsum((np.sin(th[1:])+np.sin(th[:-1]))/2*ds)]]
def score(C,O):
    d,_=cKDTree(C).query(O); return np.sqrt(np.mean(d**2))*1000,d.max()*1000,d
def resid(C,O):
    _,i=cKDTree(C).query(O); return (O-C[i]).ravel()
def fitA(O,nK,mode,seeds=5):
    from scipy.ndimage import gaussian_filter1d
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(O,axis=0).T))]; L=s[-1]
    th=gaussian_filter1d(np.unwrap(np.arctan2(*np.gradient(O,axis=0).T[::-1])),3,mode='nearest'); best=None
    for sdn in range(seeds):
        rng=np.random.default_rng(sdn)
        if sdn==0: br=np.linspace(0,L,nK+1)[1:-1]
        elif sdn==1:  # equal turning
            c=np.r_[0,np.cumsum(np.abs(np.diff(th)))]+np.linspace(0,1e-3,len(th)); br=np.interp(np.linspace(0,c[-1],nK+1)[1:-1],c,s)
        else: br=np.sort(rng.uniform(0.02*L,0.98*L,nK-1))
        edges=np.r_[0,br,L]; K=[(np.interp(edges[i+1],s,th)-np.interp(edges[i],s,th))/(edges[i+1]-edges[i]) for i in range(nK)]
        p=np.r_[O[0],th[0],K,np.log(np.diff(edges))]
        if mode==1: p=np.r_[p,np.log(2.0)]
        if mode==2: p=np.r_[p,np.full(nK-1,np.log(2.0))]
        f=lambda q:resid(curve(q,4000,nK,mode),O)
        try: q=least_squares(f,p,max_nfev=3000).x
        except Exception: continue
        e=score(curve(q,12000,nK,mode),O)
        if best is None or e[0]<best[0][0]: best=(e,q)
    return best
def fitB(O,N,seeds=4):
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(O,axis=0).T))]; L=s[-1]; best=None
    g=np.gradient(O,axis=0); t0=g[0]/np.hypot(*g[0]); t1=g[-1]/np.hypot(*g[-1])
    for sdn in range(seeds):
        rng=np.random.default_rng(sdn); u=np.linspace(0,L,N) if sdn==0 else np.sort(np.r_[0,rng.uniform(0,L,N-2),L])
        P=np.c_[np.interp(u,s,O[:,0]),np.interp(u,s,O[:,1])]; p=np.r_[P.ravel(),np.arctan2(t0[1],t0[0]),np.arctan2(t1[1],t1[0])]
        def C(q,m=None):
            P=q[:2*N].reshape(N,2); c=np.r_[0,np.cumsum(np.hypot(*np.diff(P,axis=0).T))]+np.arange(N)*1e-6
            cs=CubicSpline(c,P,bc_type=((1,np.array([np.cos(q[-2]),np.sin(q[-2])])*1.0),(1,np.array([np.cos(q[-1]),np.sin(q[-1])])*1.0)))
            return cs(np.linspace(0,c[-1],m or len(O)))
        f=lambda q:(C(q)-O).ravel()
        q=least_squares(f,p,max_nfev=3000).x; e=score(C(q,6000),O)
        if best is None or e[0]<best[0][0]: best=(e,q)
    return best
if __name__=='__main__':
    names=sys.argv[1:] or ['Vase','Vase-1','Vase-2','Vase-3','Vase-5']
    out={}; L=[]
    for nm in names:
        O=load(nm); L.append(f'== {nm}'); print(L[-1],flush=True); out[nm]={}
        for nK in (3,4,5,6,8,10):
            row=[]
            for mode,lab,nset in ((0,'sharp',2*nK),(1,'1 blend',2*nK+1),(2,'blend/join',3*nK-1)):
                b=fitA(O,nK,mode); 
                if b is None: continue
                (e,mx,d),q=b; out[nm][f'A{mode}_{nK}']=dict(rms=e,max=mx,p=q.tolist())
                row.append(f'{lab} {e:6.1f}/{mx:5.0f} ({nset} knobs)')
            L.append(f'  {nK:2d} arcs: '+' | '.join(row)); print(L[-1],flush=True)
        for N in (4,5,6,8,10,12):
            (e,mx,d),q=fitB(O,N); out[nm][f'B_{N}']=dict(rms=e,max=mx,p=q.tolist())
            L.append(f'  batten {N:2d} points + 2 end slopes ({2*N+2} knobs): {e:6.1f}/{mx:5.0f}'); print(L[-1],flush=True)
        json.dump(out,open('knob_test.json','w')); open('knob_test.txt','w').write('\n'.join(L)+'\n')
