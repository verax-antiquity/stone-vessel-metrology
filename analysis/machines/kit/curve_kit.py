"""Standard-curve kit test (French-curve idea). Each outline = a smooth chain of N circular arcs (each starts
tangent to the last). Kit idea: every arc's radius must come from one small shared set of K radii (pieces can
be flipped, so concave/convex both allowed). Steps:
 1 free chain fit per vessel (any radii)  -> the target error
 2 shared kit: K radii chosen to suit all five UnchartedX outlines together (k-means on log radius), each arc
   snapped to its nearest kit radius, lengths and start refitted
 3 baseline kit: K radii in a plain geometric series over the same range (not fitted to the vessels)
 4 leave-one-out: kit chosen from the other four, used on the fifth
If a shared kit beats the plain series clearly, the vessels may share a kit; if not, there is no sign of one."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, sys, numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
NAMES=['Vase','Vase-1','Vase-2','Vase-3','Vase-5']; N=int(sys.argv[1]) if len(sys.argv)>1 else 14
def load(name):
    O=np.array(json.load(open(f'{_A}/wholeprofile/analyse_{name}.json'))['ref'])
    if O[0,1]>O[-1,1]: O=O[::-1]
    if name!='Vase': O=O[(O[:,1]>O[:,1].min()+1.0)&(O[:,1]<O[:,1].max()-0.3)]
    return O[::2] if len(O)>700 else O
def at(x0,z0,th,L,K,sq):
    e=np.r_[0,np.cumsum(L)]; seg=np.clip(np.searchsorted(e,sq,side='right')-1,0,len(L)-1); st=[]; x,z,t=x0,z0,th
    for Li,k in zip(L,K):
        st.append((x,z,t)); kk=k if abs(k)>1e-9 else 1e-9
        x,z=x+(np.sin(t+kk*Li)-np.sin(t))/kk, z-(np.cos(t+kk*Li)-np.cos(t))/kk; t+=kk*Li
    st=np.array(st); u=sq-e[seg]; kk=np.where(np.abs(K[seg])<1e-9,1e-9,K[seg]); a,b,c=st[seg].T
    return np.c_[a+(np.sin(c+kk*u)-np.sin(c))/kk, b-(np.cos(c+kk*u)-np.cos(c))/kk]
class V:
    def __init__(s,name):
        s.name=name; s.O=load(name); s.s=np.r_[0,np.cumsum(np.hypot(*np.diff(s.O,axis=0).T))]; s.L=s.s[-1]
        g=np.gradient(s.O,axis=0); s.th0=np.arctan2(g[0,1],g[0,0])
    def lens(s,q): e=np.exp(q-q.max()); return e/e.sum()*s.L
    def fit_free(s):
        k=gaussian_filter1d(np.abs(np.gradient(np.unwrap(np.arctan2(*np.gradient(s.O,axis=0).T[::-1])))),4)+1e-3
        w=np.r_[0,np.cumsum(k[1:])]; w/=w[-1]; cuts=np.interp(np.linspace(0,1,N+1),w,s.s); L0=np.diff(cuts)
        ang=np.unwrap(np.arctan2(*np.gradient(s.O,axis=0).T[::-1])); K0=[(np.interp(cuts[i+1],s.s,ang)-np.interp(cuts[i],s.s,ang))/L0[i] for i in range(N)]
        p0=np.r_[s.O[0],s.th0,np.log(L0),K0]
        f=lambda p:(at(p[0],p[1],p[2],s.lens(p[3:3+N]),p[3+N:],s.s)-s.O).ravel()
        s.pf=least_squares(f,p0,max_nfev=3000).x; s.Kf=s.pf[3+N:]; return s.err(s.pf[:3],s.pf[3:3+N],s.Kf)
    def err(s,st,q,K):
        C=at(st[0],st[1],st[2],s.lens(q),K,np.linspace(0,s.L,20000)); d,_=cKDTree(C).query(s.O); return np.sqrt(np.mean(d**2))*1000,d.max()*1000
    def fit_kit(s,kit):
        best=None
        for rnd in range(2):
            K=s.Kf if rnd==0 else best[2]
            Rk=np.array(kit); Kq=np.sign(K)*1/Rk[np.argmin(np.abs(np.log(np.abs(1/np.where(np.abs(K)<1e-6,1e-6,K)))[:,None]-np.log(Rk)[None]),1)]
            p0=np.r_[s.pf[:3],s.pf[3:3+N]]
            f=lambda p:(at(p[0],p[1],p[2],s.lens(p[3:]),Kq,s.s)-s.O).ravel()
            p=least_squares(f,p0,max_nfev=2000).x; e=s.err(p[:3],p[3:],Kq)
            if best is None or e[0]<best[0][0]: best=(e,p,Kq)
        return best[0]
def kmeans_log(R,K,it=50):
    x=np.log(R); c=np.quantile(x,np.linspace(0.05,0.95,K))
    for _ in range(it):
        a=np.argmin(np.abs(x[:,None]-c[None]),1); c=np.array([x[a==j].mean() if np.any(a==j) else c[j] for j in range(K)])
    return np.exp(np.sort(c))
Vs=[V(n) for n in NAMES]; lines=[f'Standard-curve kit test, {N} arcs per outline (rms/max um).','1 free radii (target):']
for v in Vs: e=v.fit_free(); lines.append(f'   {v.name:7s} {e[0]:6.1f} / {e[1]:5.0f}'); print(lines[-1],flush=True)
allR=np.concatenate([1/np.maximum(np.abs(v.Kf),1e-4) for v in Vs]); allR=np.clip(allR,0.3,2000)
lines.append(f'   arc radii used: {np.percentile(allR,5):.1f} to {np.percentile(allR,95):.0f} mm (5-95%)')
for Kn in (4,6,8,12):
    shared=kmeans_log(allR,Kn); geo=np.exp(np.linspace(np.log(np.percentile(allR,3)),np.log(np.percentile(allR,97)),Kn))
    lines.append(f'K={Kn}: shared kit {np.round(shared,1).tolist()} mm')
    for v in Vs:
        es=v.fit_kit(shared); eg=v.fit_kit(geo)
        others=np.concatenate([1/np.maximum(np.abs(u.Kf),1e-4) for u in Vs if u is not v]); lo=v.fit_kit(kmeans_log(np.clip(others,0.3,2000),Kn))
        lines.append(f'   {v.name:7s} shared {es[0]:6.1f}/{es[1]:5.0f}   leave-one-out {lo[0]:6.1f}/{lo[1]:5.0f}   plain series {eg[0]:6.1f}/{eg[1]:5.0f}')
        print(lines[-1],flush=True)
open(f'curve_kit_{N}.txt','w').write('\n'.join(lines)+'\n')
