"""Easy programming, version 2: a maker marks the drawing more densely where the outline bends (equal turning of the
wall between marks), and each disc = change in radius between neighbouring marks; each peg run spans from one
mark to the one after next (overlapping by half). Still no fitting. Score = normal distance to the scan."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, numpy as np
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
exec(open(_A + '/machines/cams/easy_program.py').read().split("lines=[")[0])
lines=['Easy programming with marks closer where the outline bends (no fitting).']
for name in ['Vase-5','Vase-3','Vase-2','Vase-1','Vase']:
    O=load(name); z0,z1=O[0,1],O[-1,1]; zz=np.linspace(z0,z1,20000)
    zs=np.linspace(z0,z1,4000); rs=gaussian_filter1d(np.interp(zs,O[:,1],O[:,0]),3)
    ang=np.unwrap(np.arctan(np.gradient(rs,zs))); turn=np.r_[0,np.cumsum(np.abs(np.diff(ang)))]
    for n in (12,16,24,32,48):
        w=turn/turn[-1]*0.7+np.linspace(0,1,len(zs))*0.3     # 70% by bending, 30% even
        K=np.interp(np.linspace(0,1,n),w,zs); rK=np.interp(K,O[:,1],O[:,0]); r=np.full_like(zz,rK[0])
        Ke=np.r_[2*K[0]-K[1],K,2*K[-1]-K[-2]]
        for i in range(len(K)-1):
            st_=K[i]-(K[i]-Ke[i])/2; en=K[i+1]+(Ke[i+3]-K[i+1])/2
            r+=(rK[i+1]-rK[i])*S((zz-st_)/(en-st_))
        d,_=cKDTree(np.c_[r,zz]).query(O)
        lines.append(f'{name:7s} {n:2d} discs: rms {np.sqrt(np.mean(d**2))*1000:6.1f} um, max {d.max()*1000:5.0f} um')
    lines.append('')
print('\n'.join(lines)); open('easy_program_adaptive.txt','w').write('\n'.join(lines)+'\n')
