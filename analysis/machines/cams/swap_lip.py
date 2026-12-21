"""User's idea: let the board drive the tool's RADIUS and the pegs set the HEIGHT. Good where the outline runs
sideways (the lip), bad where it runs up (the body). PV001 lip, above the neck (z > -7.8): radius goes out
(neck -> outer lip edge) then back in (top of rim curling in), so the board runs out, then back (crank reversed once).
Each leg: z(r) = z_start + sum of half-turn disc steps. Score = normal distance to the scan."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
O=np.array(json.load(open(_A + '/wholeprofile/analyse_Vase.json'))['ref'])
i0=np.argmin(np.where((O[:,1]>-12)&(O[:,1]<-5),O[:,0],1e9)); i1=np.argmax(np.where(O[:,1]>-6,O[:,0],-1))
legs=[O[i0:i1+1],O[i1:]]
st=lambda t,t0,w: 0.5-0.5*np.cos(np.pi*np.clip((t[:,None]-t0)/w,0,1))
def fitleg(Q,n,seeds=6):
    rr=Q[:,0] if Q[-1,0]>Q[0,0] else -Q[:,0]; z=Q[:,1]; a0,a1=rr[0],rr[-1]; best=None
    for sd in range(seeds):
        rng=np.random.default_rng(sd); p=[z[0]]; lo=[-50]; hi=[10]
        for t in np.sort(rng.uniform(a0-1,a1,n)): p+=[0,t,np.log(rng.uniform(.2,3))]; lo+=[-20,a0-3,np.log(.05)]; hi+=[20,a1,np.log(20)]
        m=lambda p,t: p[0]+st(t,np.array(p[2::3]),np.exp(np.array(p[3::3])))@np.array(p[1::3])
        q=least_squares(lambda p:m(p,rr)-z,np.clip(p,lo,hi),bounds=(lo,hi)).x
        tt=np.linspace(a0,a1,4000); C=np.c_[np.abs(tt),m(q,tt)]; d,_=cKDTree(C).query(Q); e=np.sqrt(np.mean(d**2))*1000
        if best is None or e<best[0]: best=(e,d.max()*1000)
    return best
lines=['Lip with radius as the board and pegs setting height (PV001, above the neck).']
for k,Q in enumerate(legs):
    lines.append(f'leg {k+1}: r {Q[0,0]:.2f} -> {Q[-1,0]:.2f} mm, z {Q[0,1]:.2f} -> {Q[-1,1]:.2f}, {len(Q)} pts')
    for n in (2,3,4,6):
        e,mx=fitleg(Q,n); lines.append(f'   {n} discs: rms {e:5.1f} um, max {mx:5.0f} um')
print('\n'.join(lines)); open('swap_lip.txt','w').write('\n'.join(lines)+'\n')
