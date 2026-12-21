"""Unit-size test (Mark's standard-unit idea) on the over-the-top disc machine.
Each disc's throw (a, mm) is snapped to a whole number of units u; then the other settings are refitted.
If the makers used a real unit, snapping to the right u with zero offset should beat the same u slid by a random
offset (a scale that is 'off the grid'). Also a raw check: do the fitted throws, pooled over vases, sit near whole
multiples of some u more than chance (Rayleigh test, random-phase null)?"""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, os, numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
H=_A + '/'
st=lambda t,t0,w: 0.5-0.5*np.cos(np.pi*np.clip((t[:,None]-t0)/w,0,1))
def load(name):
    O=np.array(json.load(open(H+f'wholeprofile/analyse_{name}.json'))['ref'])
    if O[0,1]>O[-1,1]: O=O[::-1]
    if name!='Vase': O=O[(O[:,1]>O[:,1].min()+1.0)&(O[:,1]<O[:,1].max()-0.3)]
    return O[np.r_[True,np.diff(np.maximum.accumulate(O[:,1]))>0]]
def model(r0,a,P,t):
    t0,w1,g,w2=P.T; w1,g,w2=np.exp(w1),np.exp(g),np.exp(w2); return r0+(st(t,t0,w1)-st(t,t0+w1+g,w2))@a
VS={'Vase':'over_top_fit.json','Vase-2':'over_top_fit_Vase-2.json','Vase-3':'over_top_fit_Vase-3.json','Vase-5':'over_top_fit_Vase-5.json'}
D={}
for nm,f in VS.items():
    q=np.array(json.load(open(f))['12']['p']); O=load(nm); D[nm]=(O,q)
def snapped(nm,u,off):
    O,q=D[nm]; z,r=O[:,1],O[:,0]; P=q[1:].reshape(12,5); a=np.round((P[:,0]-off)/u)*u+off
    f=lambda x: model(x[0],a,x[1:].reshape(12,4),z)-r
    x=least_squares(f,np.r_[q[0],P[:,1:].ravel()],max_nfev=800).x
    zz=np.linspace(z[0],z[-1],8000); d,_=cKDTree(np.c_[model(x[0],a,x[1:].reshape(12,4),zz),zz]).query(O); return np.sqrt(np.mean(d**2))*1000
L=['Unit-size test, 12-disc over-the-top fits. Free-fit rms (um): '+', '.join(f"{k} {json.load(open(v))['12']['rms']:.0f}" for k,v in VS.items()),'',
   'A) throws snapped to multiples of u, rest refitted. rms um, summed over the 4 vessels: grid at 0 vs median of 4 slid grids']
rng=np.random.default_rng(0)
for u in (0.5,1,1.5,2,3,4,5,6):
    g0=sum(snapped(n,u,0) for n in D); sl=np.median([sum(snapped(n,u,o) for n in D) for o in rng.uniform(0,u,4)])
    L.append(f'  u {u:4.1f} mm: on-grid {g0:7.0f}   slid {sl:7.0f}   {"<- grid helps" if g0<0.8*sl else ""}'); print(L[-1],flush=True)
A=np.concatenate([np.abs(D[n][1][1:].reshape(12,5)[:,0]) for n in D]); A=A[A>0.05]
L+=['',f'B) raw throws, {len(A)} discs pooled: Rayleigh R vs u (R near 1 = whole multiples; chance level ~{1/np.sqrt(len(A)):.2f}, p from 2000 random-scale shuffles)']
for u in (0.5,1,1.5,2,3,4,5,6):
    R=abs(np.exp(2j*np.pi*A/u).mean()); null=[abs(np.exp(2j*np.pi*(A*rng.uniform(.8,1.2,len(A)))/u).mean()) for _ in range(2000)]
    L.append(f'  u {u:4.1f}: R {R:.2f}  p {np.mean(np.array(null)>=R):.2f}')
print('\n'.join(L[-9:])); open('unit_size.txt','w').write('\n'.join(L)+'\n')
