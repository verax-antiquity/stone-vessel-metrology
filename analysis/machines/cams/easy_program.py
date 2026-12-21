"""An easy-to-program version of the over-the-top machine. Height = board. Every peg run is the same length (2h)
and the runs start every h mm, so neighbouring discs overlap by half. Raised cosines laid like that add up to a
straight ramp, so the disc for each step only needs to be the change in radius between two marks on a drawing:
  disc i = r(z_i+1) - r(z_i), measured at marks h apart.
No fitting: read radii off a drawing or a template, at equal heights. Score = normal distance to the scan."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, sys, numpy as np
from scipy.spatial import cKDTree
def load(name):
    O=np.array(json.load(open(f'{_A}/wholeprofile/analyse_{name}.json'))['ref'])
    if O[0,1]>O[-1,1]: O=O[::-1]
    if name!='Vase': O=O[(O[:,1]>O[:,1].min()+1.0)&(O[:,1]<O[:,1].max()-0.3)]
    return O[np.r_[True,np.diff(np.maximum.accumulate(O[:,1]))>0]]
S=lambda u: 0.5-0.5*np.cos(np.pi*np.clip(u,0,1))
lines=['Easy programming: equal peg runs, disc = change in radius between marks h apart (no fitting).']
for name in ['Vase-5','Vase-3','Vase-2','Vase-1','Vase']:
    O=load(name); z0,z1=O[0,1],O[-1,1]; zz=np.linspace(z0,z1,20000)
    for h in (8,5,3,2,1):
        K=np.arange(z0-h,z1+2*h,h); rK=np.interp(K,O[:,1],O[:,0])
        r=np.full_like(zz,rK[0])
        for i in range(len(K)-1): r+=(rK[i+1]-rK[i])*S((zz-(K[i]-h/2))/(2*h))
        d,_=cKDTree(np.c_[r,zz]).query(O); n=int(np.sum((K>=z0-h)&(K<=z1)))
        lines.append(f'{name:7s} marks every {h} mm: {n:3d} discs, rms {np.sqrt(np.mean(d**2))*1000:6.1f} um, max {d.max()*1000:5.0f} um')
    lines.append('')
print('\n'.join(lines)); open('easy_program.txt','w').write('\n'.join(lines)+'\n')
