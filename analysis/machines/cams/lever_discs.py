"""Lever-ratio trick. Each disc drives its slide through a lever whose fulcrum rides on a sloped guide fixed
to the board, so the lever ratio changes steadily as the board moves: output = (a + b*(t - t0)) * step(t).
Tested with tilted slides (one disc pushes radius and height together). Same fitting/scoring as fewer_discs.py."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, sys, numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
O=np.array(json.load(open(_A + '/wholeprofile/analyse_Vase.json'))['ref'])
s=np.r_[0,np.cumsum(np.hypot(*np.diff(O,axis=0).T))]; L=s[-1]
st=lambda t,t0,w: 0.5-0.5*np.cos(np.pi*np.clip((t[:,None]-t0)/w,0,1))
def curve(p,n,t):
    r0,z0,k=p[:3]; A=p[3:3+4*n].reshape(n,4); P=p[3+4*n:].reshape(n,2)
    F=st(t,P[:,0],np.exp(P[:,1])); dt=t[:,None]-P[:,0]
    return np.c_[r0+(F*(A[:,0]+A[:,1]*dt))@np.ones(n), z0+k*t+(F*(A[:,2]+A[:,3]*dt))@np.ones(n)]
def fit(n,seeds=4):
    best=None
    for sd in range(seeds):
        rng=np.random.default_rng(sd)
        p=[O[0,0],O[0,1],(O[-1,1]-O[0,1])/L]+[0.0]*(4*n); lo=[0,-300,0]+[-40,-1,-40,-1]*n; hi=[80,50,2]+[40,1,40,1]*n
        for _ in range(n): p+=[rng.uniform(-5,L),np.log(rng.uniform(4,30))]; lo+=[-40,0]; hi+=[L,np.log(2*L)]
        q=least_squares(lambda p:(curve(p,n,s)-O).ravel(),np.clip(p,lo,hi),bounds=(lo,hi),max_nfev=4000).x
        d,_=cKDTree(curve(q,n,np.linspace(0,L,8000))).query(O); e=np.sqrt(np.mean(d**2))*1000
        if best is None or e<best[0]: best=(e,d.max()*1000,list(map(float,q)))
    return best
lines=['Lever-ratio trick (tilted slides + sloped fulcrum guide), whole outline body + lip.']
import sys
NS=[int(a) for a in sys.argv[1:]] or [6,8,10,12]; res={}
for n in NS:
    e,mx,q=fit(n); res[str(n)]=dict(p=q,rms=e,max=mx); lines.append(f'tilted + sloped lever   {n:2d} discs: rms {e:6.1f} um, max {mx:5.0f} um'); print(lines[-1],flush=True)
json.dump(res,open('lever_discs.json','w'))
if len(NS)==4: open('lever_discs.txt','w').write('\n'.join(lines)+'\n')
