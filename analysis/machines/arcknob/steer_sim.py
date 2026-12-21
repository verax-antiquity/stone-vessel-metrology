"""P6 arc-knob machine: a steered trolley on a 4:1 drawing board draws the outline; a pantograph copies it to the jar.
Rear axle traces the curve (bicycle model): curvature = tan(steer)/W. The steering arm rides a programme drum: each
arc = one cam step (height = steering setting = radius knob), its length on the drum = arc length (the drum is
turned by an odometer wheel). Every step has the same ramp, so the change between arcs is eased over the same
travel: the machine's own blend. Simulated with making errors; error measured on the jar (board / 4)."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, numpy as np, sys
from scipy.spatial import cKDTree
sys.path.insert(0,_A + '/machines/knobs'); exec(open(_A + '/machines/knobs/knob_test.py').read().split("if __name__")[0])
D=json.load(open(_A + '/machines/knobs/knob_test.json'))
SC=4.0; W=40.0   # board scale, wheelbase mm on board
def run(nm,k,rng,sd_steer=0.0,sd_len=0.0,slip=0.0,drum_backlash=0.0):
    p=np.array(D[nm][f'A1_{k}']['p']); n=int(k); O=load(nm)
    K=p[3:3+n]/SC; Ls=np.exp(p[3+n:3+2*n])*SC; w=np.exp(p[3+2*n])*SC
    st=np.arctan(K*W)+rng.normal(0,np.radians(sd_steer),n)       # steering set per cam step
    Ls=Ls+rng.normal(0,sd_len,n)                                    # cam step lengths on the drum (board mm)
    L=Ls.sum(); m=40000; s=np.linspace(0,L,m); br=np.cumsum(Ls)[:-1]+drum_backlash
    kap=kappa(s,np.tan(st)/W,br,np.full(n-1,w))
    ds=L/(m-1)*(1+rng.normal(0,slip,m))                            # wheel slip
    th=p[2]+np.cumsum(kap*ds); x=p[0]*SC+np.cumsum(np.cos(th)*ds); z=p[1]*SC+np.cumsum(np.sin(th)*ds)
    C=np.c_[x,z]/SC; d,_=cKDTree(C).query(O); return np.sqrt(np.mean(d**2))*1000,d.max()*1000,np.degrees(np.abs(st)).max()
L=['P6 steered-trolley arc-knob machine (4:1 board, wheelbase 40 mm). Jar error rms/max um, mean of 10 builds.']
cases=[('ideal',0,0,0),('steer 0.1 deg, length 0.2 mm',0.1,0.2,0),('steer 0.25 deg, length 0.5 mm',0.25,0.5,0),('+ wheel slip 0.1%',0.1,0.2,0.001),('steer 0.5 deg, length 1 mm, slip 0.2%',0.5,1.0,0.002)]
for nm,k in (('Vase','10'),('Vase-2','8'),('Vase-3','8'),('Vase-5','8')):
    row=[]
    for lab,a,b,c in cases:
        R=[run(nm,k,np.random.default_rng(i),a,b,c) for i in range(10 if lab!='ideal' else 1)]
        e=np.mean([r[0] for r in R]); mx=np.mean([r[1] for r in R]); row.append(f'{lab}: {e:.0f}/{mx:.0f}')
    L.append(f'{nm:7s} (max steer {R[0][2]:.0f} deg) | '+' | '.join(row)); print(L[-1],flush=True)
open('steer_sim.txt','w').write('\n'.join(L)+'\n')
