"""Batten + corner blocks. Where the outline bends tighter than the strip can (radius < Rmin), a fixed block
(one circular arc, a carved corner piece) gives the shape; the strip, through pegs, does the rest and runs tangent
onto each block. Rmin follows from strip thickness t: Rmin = t/(2*strain limit), divided by 4 on a 4:1 pantograph.
Scores: rms/max um normal distance to the scan; number of blocks."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, numpy as np
from scipy.interpolate import CubicSpline
from scipy.ndimage import gaussian_filter1d
from scipy.spatial import cKDTree
H=_A + '/wholeprofile/'
def load(name):
    O=np.array(json.load(open(H+f'analyse_{name}.json'))['ref'])
    if O[0,1]>O[-1,1]: O=O[::-1]
    if name!='Vase': O=O[(O[:,1]>O[:,1].min()+1.0)&(O[:,1]<O[:,1].max()-0.3)]
    return O
def arcfit(P):
    A=np.c_[2*P,np.ones(len(P))]; b=(P**2).sum(1); c=np.linalg.lstsq(A,b,rcond=None)[0]; R=np.sqrt(c[2]+c[0]**2+c[1]**2)
    return c[:2],R
def run(O,Rmin,peg_mm=4.0):
    s=np.r_[0,np.cumsum(np.hypot(*np.diff(O,axis=0).T))]; S=np.linspace(0,s[-1],int(s[-1]/0.05)); Q=np.c_[np.interp(S,s,O[:,0]),np.interp(S,s,O[:,1])]
    th=np.unwrap(np.arctan2(*np.gradient(Q,axis=0).T[::-1])); k=np.abs(np.gradient(gaussian_filter1d(th,10),S))
    tight=k>1/Rmin; idx=np.flatnonzero(np.diff(np.r_[0,tight.astype(int),0]))
    blocks=[(a,b) for a,b in zip(idx[::2],idx[1::2]) if b-a>2]
    C=[]; used=np.zeros(len(S),bool)
    for a,b in blocks:   # each block = best arc over its span, drawn exactly (padded 0.3 mm each side)
        a=max(a-6,0); b=min(b+6,len(S)); c,R=arcfit(Q[a:b]); v=Q[a:b]-c; C.append(c+v/np.hypot(*v.T)[:,None]*R); used[a:b]=True
    seg=np.flatnonzero(np.diff(np.r_[0,(~used).astype(int),0])); npegs=0
    for a,b in zip(seg[::2],seg[1::2]):   # strip spans: pegs every peg_mm, clamped to the scan tangent at both ends (runs onto blocks)
        if b-a<3: C.append(Q[a:b]); continue
        m=max(int((S[b-1]-S[a])/peg_mm),1); ii=np.linspace(a,b-1,m+1).astype(int); npegs+=m+1
        g=np.gradient(Q,axis=0); bc=((1,g[a]/np.hypot(*g[a])*(S[ii[-1]]-S[ii[0]])/(S[ii[-1]]-S[ii[0]])),(1,g[b-1]/np.hypot(*g[b-1])))
        cs=CubicSpline(S[ii],Q[ii],bc_type=bc); C.append(cs(np.linspace(S[a],S[b-1],(b-a)*4)))
    C=np.vstack(C); d,_=cKDTree(C).query(O); return np.sqrt(np.mean(d**2))*1000,d.max()*1000,len(blocks),npegs
L=['Batten + corner blocks. Strip limit Rmin = tightest radius the strip may take (full-size mm). Pegs every 4 mm.',
   'Rmin 15 mm ~ 1 mm wood or 0.36 mm bronze strip on a 4:1 pantograph; 40 mm ~ 2.6 mm wood.','']
for nm in ('Vase','Vase-1','Vase-2','Vase-3','Vase-5'):
    O=load(nm); row=[]
    for Rmin in (5,10,15,25,40):
        e,mx,nb,npg=run(O,Rmin); row.append(f'Rmin {Rmin:2d}: {e:4.0f}/{mx:4.0f} um, {nb} blocks')
    L.append(f'{nm:7s} '+' | '.join(row)); print(L[-1],flush=True)
open('batten_blocks.txt','w').write('\n'.join(L)+'\n')
