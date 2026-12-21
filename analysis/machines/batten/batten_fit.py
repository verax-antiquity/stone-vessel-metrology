"""A bendy batten (shipwright's spline) held by pegs: an adjustable template. A thin even strip pinned at points
takes the smoothest curve through them (close to a cubic spline). Programming = put pegs on points read straight
off a drawing; no calculation. Test: natural cubic spline (in arc length) through N points ON the scan outline,
pegs (a) evenly spaced along the outline, (b) a maker's choice: a few extra where it bends. Score = normal distance."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, numpy as np
from scipy.interpolate import CubicSpline
from scipy.spatial import cKDTree
from scipy.ndimage import gaussian_filter1d
def load(name):
    O=np.array(json.load(open(f'{_A}/wholeprofile/analyse_{name}.json'))['ref'])
    if O[0,1]>O[-1,1]: O=O[::-1]
    if name!='Vase': O=O[(O[:,1]>O[:,1].min()+1.0)&(O[:,1]<O[:,1].max()-0.3)]
    return O
lines=['Batten (bendy strip on pegs) = adjustable template. Pegs placed ON the outline, no calculation.']
for name in ['Vase','Vase-1','Vase-2','Vase-3','Vase-5']:
    O=load(name); s=np.r_[0,np.cumsum(np.hypot(*np.diff(O,axis=0).T))]
    k=gaussian_filter1d(np.abs(np.gradient(np.unwrap(np.arctan2(*np.gradient(O,axis=0).T[::-1])))),5)
    bend=np.r_[0,np.cumsum((k[1:]+k[:-1])/2)]
    for mode in ('even','bends'):
        row=[]
        for n in (6,8,10,12,16,20,30,40):
            w=s/s[-1] if mode=='even' else 0.5*s/s[-1]+0.5*bend/bend[-1]
            idx=np.unique(np.searchsorted(w,np.linspace(0,1,n)).clip(0,len(O)-1))
            cs=CubicSpline(s[idx],O[idx],bc_type='natural'); C=cs(np.linspace(0,s[-1],20000))
            d,_=cKDTree(C).query(O); row.append(f'{n}:{np.sqrt(np.mean(d**2))*1000:.0f}/{d.max()*1000:.0f}')
        lines.append(f'{name:7s} pegs {mode:5s}  '+'  '.join(row))
lines.append('Each entry  pegs: rms/max um.')
print('\n'.join(lines)); open('batten/batten_fit.txt','w').write('\n'.join(lines)+'\n')
