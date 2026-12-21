"""P6b fixed-pivot arc-knob machine. Each arc = an arm on a fixed pivot: knobs = pivot (r, z) and arm length.
The tool rides on a hand-over lever joining the tips of the current arm and the next one; through a hand-over zone
the tool's point on the lever slides from one end to the other (a cam on the height drive), so the tool position is
a weighted average of the two arcs: the machine's own easing. Arcs are placed absolutely, so errors stay local.
Fit: arc chain + one hand-over length. Then making errors on pivots/arms (4:1 board) and the jar error."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, sys, numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
exec(open(_A + '/machines/knobs/knob_test.py').read().split("if __name__")[0])
D=json.load(open(_A + '/machines/knobs/knob_test.json'))
def arcs_from(p,n):
    x0,z0,th=p[:3]; K=p[3:3+n]; Ls=np.exp(p[3+n:3+2*n]); P=np.array([x0,z0]); A=[]; s0=0
    for k,l in zip(K,Ls):
        k=k if abs(k)>1e-6 else 1e-6; c=P+np.array([-np.sin(th),np.cos(th)])/k; R=1/k   # signed radius
        A.append(dict(c=c,R=R,phi0=th-np.pi/2*np.sign(1) ,th0=th,k=k,s0=s0,P0=P.copy()))
        P=P+np.array([np.sin(th+k*l)-np.sin(th),-(np.cos(th+k*l)-np.cos(th))])/k; th=th+k*l; s0+=l
    return A,s0
def pt(a,s,dc=(0,0),dR=0):  # point of arc a at path distance s (extended beyond its ends), placed from its pivot
    th=a['th0']+a['k']*(s-a['s0']); R=a['R']+dR*np.sign(a['R'])
    return a['c']+np.array(dc)+R*np.c_[np.sin(th),-np.cos(th)]
def tool(p,n,w,m=6000,err=None):
    A,L=arcs_from(p,n); s=np.linspace(0,L,m); br=np.array([a['s0'] for a in A[1:]])
    j=np.searchsorted(br,s); E=err or [((0,0),0)]*n
    out=np.zeros((m,2))
    for i in range(n):
        sel=j==i; out[sel]=pt(A[i],s[sel],*E[i])
    for i,b in enumerate(br):   # hand-over zones: weighted average of arc i and i+1
        sel=np.abs(s-b)<w/2; t=(s[sel]-(b-w/2))/w; t=t*t*(3-2*t)
        out[sel]=(1-t)[:,None]*pt(A[i],s[sel],*E[i])+t[:,None]*pt(A[i+1],s[sel],*E[i+1])
    return out
def fit(nm,k):
    p=np.array(D[nm][f'A1_{k}']['p']); n=int(k); O=load(nm); q0=np.r_[p[:3+2*n],p[3+2*n]+np.log(2)]
    f=lambda q:resid(tool(q[:-1],n,np.exp(q[-1]),3000),O)
    q=least_squares(f,q0,max_nfev=1500).x; return q,O,n
L=['P6b fixed-pivot arc-knob machine (4:1 board). Jar error rms/max um; errors on board pivots and arm lengths, mean of 10 builds.']
res={}
for nm,k in (('Vase','10'),('Vase-2','8'),('Vase-3','8'),('Vase-5','8')):
    q,O,n=fit(nm,k); w=np.exp(q[-1]); row=[]
    for sd in (0,0.05,0.1,0.2):
        R=[]
        for b in range(10 if sd else 1):
            rng=np.random.default_rng(b); E=[(tuple(rng.normal(0,sd/4,2)),rng.normal(0,sd/4)) for _ in range(n)]
            C=tool(q[:-1],n,w,12000,E); d,_=cKDTree(C).query(O); R.append((np.sqrt(np.mean(d**2))*1000,d.max()*1000))
        R=np.mean(R,0); row.append(f'board sd {sd} mm: {R[0]:.0f}/{R[1]:.0f}')
    res[nm]=dict(q=q.tolist(),n=n)
    L.append(f'{nm:7s} {n} arms, hand-over {w:.1f} mm on the jar | '+' | '.join(row)); print(L[-1],flush=True)
open('pivot_sim.txt','w').write('\n'.join(L)+'\n'); json.dump(res,open('pivot_sim.json','w'))
