"""Handle lanes for the peg-board machine. At a handle stop of the turntable a lever slides an extra
row of H discs into mesh with an extra group of peg lanes; their sum is added to the tool radius.
Handle outline is single-valued in z, so the height axis is untouched. Target: dr(t) = handle_r(z(t)) - r(t),
zero outside the handle. Error = normal distance of the cut to the scanned handle outline."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, numpy as np
from scipy.optimize import least_squares
from scipy.spatial import cKDTree
H=_A + '/machines/cams/'
O=np.array(json.load(open(_A + '/wholeprofile/analyse_Vase.json'))['ref'])
HO=np.array(json.load(open(_A + '/wholeprofile/handle_bars_Vase.json'))['outline'])
s=np.r_[0,np.cumsum(np.hypot(*np.diff(O,axis=0).T))]; L=s[-1]; tt=np.linspace(0,L,8000)
def steps(p,t,n,off=0):
    y=np.zeros_like(t)
    for i in range(n):
        a,t0,lw=p[off+3*i:off+3*i+3]; u=np.clip((t-t0)/np.exp(lw),0,1); y+=a*(0.5-0.5*np.cos(np.pi*u))
    return y
pr=json.load(open(H+'two_axis_fit.json'))['12']['r']; pz=json.load(open(H+'two_axis_ramp.json'))['12']['z']
r=pr[0]+steps(pr,tt,12,1); z=pz[0]+pz[1]*tt+steps(pz,tt,12,2)
inH=(z>=HO[0,1])&(z<=HO[-1,1]); target=np.where(inH,np.interp(z,HO[:,1],HO[:,0])-r,0.0)
ta,tb=tt[inH][0],tt[inH][-1]; tree=cKDTree(HO); out={}; lines=[f'Handle lanes: handle spans master {ta:.1f}-{tb:.1f} mm; peak extra radius {target.max():.2f} mm.']
for n in (6,8,10,12):
    best=None
    for seed in range(6):
        rng=np.random.default_rng(seed); t0s=np.sort(rng.uniform(ta-3,tb,n))
        p0=sum([[0.0,t,np.log(rng.uniform(2,10))] for t in t0s],[])
        lo=[-30,ta-15,np.log(0.5)]*n; hi=[30,tb+5,np.log(40)]*n
        w=np.where(inH,1.0,0.3)
        q=least_squares(lambda p:(steps(p,tt,n)-target)*w,np.clip(p0,lo,hi),bounds=(lo,hi)).x
        cut=np.c_[r+steps(q,tt,n),z]; d,_=cKDTree(cut).query(HO); e=np.sqrt(np.mean(d**2))*1000
        leak=np.abs(steps(q,tt,n)[~inH]).max()*1000
        if best is None or e<best[0]: best=(e,q,d.max()*1000,leak)
    e,q,mx,leak=best; out[str(n)]=dict(h=list(map(float,q)),rms_um=e,max_um=mx,leak_um=leak)
    lines.append(f'N={n:2d} handle discs: rms {e:5.1f} um, max {mx:5.0f} um on the handle; off-handle leftover {leak:4.0f} um; largest {max(abs(q[0::3])):.1f} mm')
json.dump(out,open(H+'handle_lanes.json','w')); open(H+'handle_lanes.txt','w').write('\n'.join(lines)+'\n'); print('\n'.join(lines))
