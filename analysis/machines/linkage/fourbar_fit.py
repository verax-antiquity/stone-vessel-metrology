"""Four-bar linkage as a curve generator. Two fixed pivots A, D; crank AB, coupler BC, rocker CD; a tracing point P
fixed to the coupler. Turning the crank, P traces a coupler curve. Settings: pivot positions, 3 rod lengths,
where P sits on the coupler, and how far the crank turns. Question: can one linkage (or 2-3, one per section)
trace a vase outline? Fitted by global search; score = normal distance (both ways) to the scan.
Usage: python3 fourbar_fit.py NAME [pieces]"""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, sys, numpy as np
from scipy.optimize import differential_evolution, least_squares
from scipy.spatial import cKDTree
NAME=sys.argv[1]; PIECES=[int(a) for a in sys.argv[2:]] or [1,2,3]
O=np.array(json.load(open(f'{_A}/wholeprofile/analyse_{NAME}.json'))['ref'])
if O[0,1]>O[-1,1]: O=O[::-1]
if NAME!='Vase': O=O[(O[:,1]>O[:,1].min()+1.0)&(O[:,1]<O[:,1].max()-0.3)]
O=O-O.mean(0)
def coupler(p,m=400):
    ax,ay,dx,dy,a,b,c,pu,pv,t0,dt,mode=p
    t=t0+np.linspace(0,1,m)*dt; B=np.c_[ax+a*np.cos(t),ay+a*np.sin(t)]
    D=np.array([dx,dy]); v=D-B; d=np.hypot(*v.T)
    ok=(d<b+c)&(d>abs(b-c))
    if ok.sum()<m*0.98: return None
    x=(d**2+b**2-c**2)/(2*d); h=np.sqrt(np.maximum(b**2-x**2,0)); u=v/d[:,None]; n=np.c_[-u[:,1],u[:,0]]
    C=B+u*x[:,None]+(1 if mode>0 else -1)*n*h[:,None]
    e=(C-B)/b; f=np.c_[-e[:,1],e[:,0]]; return B+e*pu+f*pv
def score(p,Q,TQ):
    P=coupler(p)
    if P is None: return 1e3
    d1,_=TQ.query(P); d2,_=cKDTree(P).query(Q); return np.sqrt(np.mean(d1**2)+np.mean(d2**2))
def fit(Q,seed):
    TQ=cKDTree(Q); S=np.ptp(Q,0).max(); c=Q.mean(0)
    bnd=[(c[0]-2*S,c[0]+2*S),(c[1]-2*S,c[1]+2*S),(c[0]-2*S,c[0]+2*S),(c[1]-2*S,c[1]+2*S),(0.05*S,2*S),(0.1*S,3*S),(0.1*S,3*S),(-2*S,2*S),(-2*S,2*S),(-np.pi,np.pi),(0.1,2*np.pi),(-1,1)]
    r=differential_evolution(lambda p:score(p,Q,TQ),bnd,seed=seed,popsize=25,maxiter=400,tol=1e-8,polish=True,workers=1)
    P=coupler(r.x,4000); d,_=cKDTree(P).query(Q) if P is not None else (np.full(len(Q),9.9),0)
    return np.sqrt(np.mean(d**2))*1000,d.max()*1000,r.x
s=np.r_[0,np.cumsum(np.hypot(*np.diff(O,axis=0).T))]
lines=[f'Four-bar linkage on {NAME} (rms/max um, worst piece shown for max).']
for k in PIECES:
    cuts=np.linspace(0,s[-1],k+1); E=[];M=[]
    for i in range(k):
        Q=O[(s>=cuts[i])&(s<=cuts[i+1])]; best=min((fit(Q,sd) for sd in range(3)),key=lambda t:t[0]); E.append((best[0]**2)*len(Q)); M.append(best[1])
    rms=np.sqrt(sum(E)/len(O)); lines.append(f'{k} linkage(s), {12*k} settings: rms {rms:6.1f}, max {max(M):5.0f}'); print(lines[-1],flush=True)
open(f'fourbar_{NAME}.txt','w').write('\n'.join(lines)+'\n')
