"""Handles for the over-the-top machine (height = board). At handle stops a lever drops an extra row of H discs
onto their own peg lanes; their sum adds to the radius. Target: handle outline minus the body cut, in the handle band.
Usage: python3 handle_overtop.py Vase-5 [n_body]"""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, sys, numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
NAME=sys.argv[1]; NB=sys.argv[2] if len(sys.argv)>2 else '12'; H=_A + '/machines/cams/'
A=json.load(open(f'{_A}/wholeprofile/analyse_{NAME}.json'))
HO=np.array(A['handle']); HO=HO[::-1] if HO[0,1]>HO[-1,1] else HO
st=lambda t,t0,w: 0.5-0.5*np.cos(np.pi*np.clip((t[:,None]-t0)/w,0,1))
def model(p,n,t):
    P=np.array(p[1:]).reshape(n,5); a,t0,w1,g,w2=P.T; w1,g,w2=np.exp(w1),np.exp(g),np.exp(w2)
    return p[0]+(st(t,t0,w1)-st(t,t0+w1+g,w2))@a
pb=json.load(open(H+f'over_top_fit_{NAME}.json'))[NB]['p']; nb=int(NB)
zmax=HO[:,1].max()-0.3
band=HO[(HO[:,1]>HO[:,1].min()+1)&(HO[:,1]<zmax)]
z=band[:,1]; body=model(pb,nb,z); dr=band[:,0]-body
on=dr>0.05; za,zb=z[on].min(),z[on].max()
sel=(z>za-4)&(z<zb+0.01); Hz=z[sel]; Ht=np.where(dr[sel]>0.05,dr[sel],0.0); HB=band[sel]
zz=np.linspace(Hz.min(),Hz.max(),4000)
out={}; lines=[f'{NAME} handle: stands out between z {za:.1f} and {zb:.1f} mm, up to {dr.max():.2f} mm beyond the body cut.']
for n in (4,6,8):
    best=None
    for sd in range(6):
        rng=np.random.default_rng(sd); p=[0.0]; lo=[-1e-9]; hi=[1e-9]
        for t0 in np.sort(rng.uniform(za-3,zb,n)):
            p+=[0.0,t0,np.log(rng.uniform(1,8)),np.log(rng.uniform(.5,10)),np.log(rng.uniform(1,8))]
            lo+=[-30,za-15,np.log(.2),np.log(.05),np.log(.2)]; hi+=[30,zb,np.log(60),np.log(200),np.log(60)]
        q=least_squares(lambda p:model(p,n,Hz)-Ht,np.clip(p,lo,hi),bounds=(lo,hi),max_nfev=5000).x
        cut=np.c_[model(pb,nb,zz)+model(q,n,zz),zz]; d,_=cKDTree(cut).query(HB); e=np.sqrt(np.mean(d**2))*1000
        if best is None or e<best[0]: best=(e,d.max()*1000,q)
    e,mx,q=best; out[str(n)]=dict(p=list(map(float,q)),rms=e,max=mx)
    lines.append(f'{n} H discs: rms {e:5.1f} um, max {mx:5.0f} um over the handle band'); print(lines[-1],flush=True)
out['band']=[float(Hz.min()),float(Hz.max())]; out['outline']=HB[::2].round(3).tolist()
json.dump(out,open(H+f'handle_overtop_{NAME}.json','w')); open(H+f'handle_overtop_{NAME}.txt','w').write(lines[0]+'\n'+'\n'.join(lines[1:])+'\n'); print(lines[0])
