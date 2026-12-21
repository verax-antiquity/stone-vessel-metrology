"""Over-the-top discs with height as the master (board travel = tool height, no Z discs).
Each lane may hold two peg runs: first half turn pushes out, the disc rests at the top, the second half turn carries on
round and brings it back (no reversing). A second run placed past the end leaves the disc one-way.
Fit r(z) on PV001 outline; score = normal distance."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
import sys
NAME=sys.argv[1] if len(sys.argv)>1 else 'Vase'
O=np.array(json.load(open(f'{_A}/wholeprofile/analyse_{NAME}.json'))['ref'])
if O[0,1]>O[-1,1]: O=O[::-1]
if NAME!='Vase': O=O[(O[:,1]>O[:,1].min()+1.0)&(O[:,1]<O[:,1].max()-0.3)]   # drop flat base underside and rim top
import os
keep=np.r_[True,np.diff(np.maximum.accumulate(O[:,1]))>0]; O=O[keep]   # drop the odd point where the outline steps back down
if os.environ.get('ZTOP'): O=O[O[:,1]<float(os.environ['ZTOP'])]; NAME=NAME+'_body'
print(NAME,'z increasing:',bool(np.all(np.diff(O[:,1])>0)),flush=True)
z=O[:,1]; r=O[:,0]; Z0,Z1=z[0],z[-1]; zz=np.linspace(Z0,Z1,8000)
st=lambda t,t0,w: 0.5-0.5*np.cos(np.pi*np.clip((t[:,None]-t0)/w,0,1))
def model(p,n,t):
    P=p[1:].reshape(n,5); a,t0,w1,g,w2=P.T; w1,g,w2=np.exp(w1),np.exp(g),np.exp(w2)
    F=st(t,t0,w1)-st(t,t0+w1+g,w2); return p[0]+F@a, P
out={}; lines=['Over-the-top discs, height = board travel (no Z discs).']
NS=[int(a) for a in sys.argv[2:]] or [6,8,10,12,16]
for n in NS:
    best=None
    for sd in range(int(os.environ.get("SEEDS","4"))):
        rng=np.random.default_rng(sd); p=[r[0]]; lo=[0]; hi=[80]
        for t0 in np.sort(rng.uniform(Z0-3,Z1,n)):
            p+=[0.0,t0,np.log(rng.uniform(2,20)),np.log(rng.uniform(1,40)),np.log(rng.uniform(2,20))]
            lo+=[-40,Z0-40,np.log(.2),np.log(.1),np.log(.2)]; hi+=[40,Z1,np.log(150),np.log(300),np.log(150)]
        q=least_squares(lambda p:model(p,n,z)[0]-r,np.clip(p,lo,hi),bounds=(lo,hi),max_nfev=5000).x
        d,_=cKDTree(np.c_[model(q,n,zz)[0],zz]).query(O); e=np.sqrt(np.mean(d**2))*1000
        if best is None or e<best[0]: best=(e,d.max()*1000,q)
    e,mx,q=best; P=q[1:].reshape(n,5); trips=int(np.sum(P[:,1]+np.exp(P[:,2])+np.exp(P[:,3])<Z1))
    lip=np.abs(cKDTree(np.c_[model(q,n,zz)[0],zz]).query(O[z>Z1-8])[0]).max()*1000
    out[str(n)]=dict(p=list(map(float,q)),rms=e,max=mx)
    lines.append(f'{n:2d} discs ({trips} make round trips): rms {e:6.1f} um, max {mx:5.0f} um, lip max {lip:5.0f} um'); print(lines[-1],flush=True)
json.dump(out,open('over_top_fit.json' if NAME=='Vase' else f'over_top_fit_{NAME}.json','w')); open('over_top_fit.txt' if NAME=='Vase' else f'over_top_fit_{NAME}.txt','w').write('\n'.join(lines)+'\n')
