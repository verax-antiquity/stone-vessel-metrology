"""Can fewer discs do the whole outline (body + lip, no handle)? Master t = arc length; fitted on (r(t), z(t)),
scored as normal distance of the cut to the PV001 outline. Height keeps its steady rise in every case.
 base   separate stacks: n R discs + n Z discs
 A      tilted slides: one disc pushes radius and height together (slide at an angle) -> each disc a 2-D step
 B      round trips: one lane holds two peg runs, so the disc goes out and comes back (a bump); separate R and Z stacks
 C      tilted slides + round trips"""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, sys, numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
O=np.array(json.load(open(_A + '/wholeprofile/analyse_Vase.json'))['ref'])
s=np.r_[0,np.cumsum(np.hypot(*np.diff(O,axis=0).T))]; L=s[-1]
st=lambda t,t0,w: 0.5-0.5*np.cos(np.pi*np.clip((t[:,None]-t0)/w,0,1))
def shapes(t,P,trip):
    t0,w=P[:,0],np.exp(P[:,1]); f=st(t,t0,w)
    if trip: f=f-st(t,t0+w+np.exp(P[:,2]),np.exp(P[:,3]))
    return f
def curve(p,n,mode,t):
    r0,z0,k=p[:3]; trip=mode in 'BC'; m=4 if trip else 2
    if mode in 'AC':
        A=p[3:3+2*n].reshape(n,2); P=p[3+2*n:].reshape(n,m); F=shapes(t,P,trip); return np.c_[r0+F@A[:,0], z0+k*t+F@A[:,1]]
    Ar=p[3:3+n]; Az=p[3+n:3+2*n]; P=p[3+2*n:].reshape(2*n,m); F=shapes(t,P,trip)
    return np.c_[r0+F[:,:n]@Ar, z0+k*t+F[:,n:]@Az]
def fit(n,mode,seeds=4):
    trip=mode in 'BC'; m=4 if trip else 2; nt=n if mode in 'AC' else 2*n; best=None
    for sd in range(seeds):
        rng=np.random.default_rng(sd)
        p=[O[0,0],O[0,1],(O[-1,1]-O[0,1])/L]+[0.0]*(2*n); lo=[0,-300,0]+[-40]*(2*n); hi=[80,50,2]+[40]*(2*n)
        for _ in range(nt):
            p+=[rng.uniform(-5,L),np.log(rng.uniform(4,30))]; lo+=[-40,np.log(1)]; hi+=[L,np.log(2*L)]
            if trip: p+=[np.log(rng.uniform(2,30)),np.log(rng.uniform(4,30))]; lo+=[np.log(.3),np.log(1)]; hi+=[np.log(2*L),np.log(2*L)]
        p=np.clip(p,lo,hi)
        q=least_squares(lambda p:(curve(p,n,mode,s)-O).ravel(),p,bounds=(lo,hi),max_nfev=4000).x
        d,_=cKDTree(curve(q,n,mode,np.linspace(0,L,8000))).query(O); e=np.sqrt(np.mean(d**2))*1000
        if best is None or e<best[0]: best=(e,d.max()*1000)
    return best
ALL=[('base',(8,12)),('A',(8,10,12,14,16)),('B',(4,6,8)),('C',(5,6,8,10))]
runs=[r for r in ALL if r[0] in sys.argv[1:]] or ALL
names={'base':'separate R+Z stacks','A':'tilted slides','B':'round trips','C':'tilted + round trips'}
lines=['Discs needed for the whole outline (body + lip). discs = physical discs; rms/max = normal distance to the scan.']
for mode,ns in runs:
    for n in ns:
        e,mx=fit(n,mode); nd=n if mode in 'AC' else 2*n
        lines.append(f'{names[mode]:22s} {nd:2d} discs: rms {e:6.1f} um, max {mx:5.0f} um'); print(lines[-1],flush=True)
open('fewer_discs_'+'_'.join(r[0] for r in runs)+'.txt','w').write('\n'.join(lines)+'\n')
