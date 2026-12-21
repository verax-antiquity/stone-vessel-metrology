"""Method fingerprints in the outline (radius averaged over angle, 0.25 mm steps in height).
What each way of making leaves:
  CNC with G02/G03 arcs: curvature flat along each arc, jumping at joins (high step-likeness).
  CNC with G01 short lines (common in 1970s-80s CAM): regular small facets, a periodic ripple at the segment length.
  Hand facets then sanding: irregular flats; ripple with no regular period.
  Cam/disc or batten machines: curvature changes smoothly (low step-likeness), no ripple.
Measures: step = step-likeness of curvature (curvature.py); ripple = rms of the residual from a smooth fit
(spline, knots every 4 mm), in um; period = height of the strongest spectral peak (wavelength 0.5-4 mm) over the median of that band
(noise alone gives about 5-10; a regular facet or stepover gives much more). Controls: synthetic PV001-shaped profiles made each way."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import os, sys, json, glob, re, numpy as np
from scipy.interpolate import LSQUnivariateSpline
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from profile_fits import profile
from curvature import curvature, steplike
S=_W + ''
import io,contextlib
with contextlib.redirect_stdout(io.StringIO()):
    sys.path.insert(0,_A + '/modref'); from compare import group
def metrics(z,r):
    t=np.arange(z[0]+4,z[-1]-4,4.0); sp=LSQUnivariateSpline(z,r,t,k=3); e=r-sp(z)
    e=e[8:-8]; e=e-e.mean(); P=np.abs(np.fft.rfft(e*np.hanning(len(e))))**2; f=np.fft.rfftfreq(len(e),0.25)
    band=(f>=0.25)&(f<=2.0); Pb=P[band]
    per=float(Pb.max()/np.median(Pb)) if band.sum()>5 else 0.0   # strongest regular period vs typical: ~5-10 for noise
    s,k=curvature(z,r); return steplike(k),np.sqrt(np.mean(e**2))*1000,per
def synth(kind,z,r,rng):
    t=np.arange(z[0]+4,z[-1]-4,4.0); base=LSQUnivariateSpline(z,r,t,k=3)(z)
    if kind=='CNC G01 lines 1 mm':
        knots=np.arange(z[0],z[-1]+1,1.0); return z,np.interp(z,knots,np.interp(knots,z,base))+rng.normal(0,0.002,len(z))
    if kind=='CNC G01 lines 2 mm':
        knots=np.arange(z[0],z[-1]+2,2.0); return z,np.interp(z,knots,np.interp(knots,z,base))+rng.normal(0,0.002,len(z))
    if kind=='CNC scallops 0.5 mm stepover':
        return z,base+0.004*np.abs(np.sin(np.pi*z/0.5))+rng.normal(0,0.002,len(z))
    if kind=='hand facets 2-8 mm + light sanding':
        kn=[z[0]]
        while kn[-1]<z[-1]: kn.append(kn[-1]+rng.uniform(2,8))
        kn=np.array(kn); y=np.interp(z,kn,np.interp(kn,z,base)+rng.normal(0,0.03,len(kn)))
        from scipy.ndimage import gaussian_filter1d; return z,gaussian_filter1d(y,2)+rng.normal(0,0.002,len(z))
    if kind=='smooth machine (cams, batten)':
        return z,base+rng.normal(0,0.002,len(z))
rows=[]
names=sorted(os.path.basename(f)[:-5] for f in glob.glob(S+'/oor/*.json'))
for n in names:
    g=group(n)
    if g is None or 'mask' in n.lower() or n.startswith('SYN'): continue
    try: z,r=profile(n); m=metrics(z,r)
    except Exception as ex: continue
    rows.append((g,n)+m)
L=['Fingerprints. step = curvature step-likeness; ripple = um rms off a smooth fit (4 mm knots); period = strongest peak / median power, wavelengths 0.5-4 mm (noise ~5-10).','','Controls (PV001 shape, scanner noise 2 um):']
z,r=profile('Vase'); rng=np.random.default_rng(0)
for kind in ['smooth machine (cams, batten)','CNC G01 lines 1 mm','CNC G01 lines 2 mm','CNC scallops 0.5 mm stepover','hand facets 2-8 mm + light sanding']:
    m=np.mean([metrics(*synth(kind,z,r,np.random.default_rng(i))) for i in range(5)],0)
    L.append(f'  {kind:36s} step {m[0]:.2f}  ripple {m[1]:5.1f}  period {m[2]:.2f}')
L+=['','Scans, median per group (n):']
import collections; G=collections.defaultdict(list)
for row in rows: G[row[0]].append(row[2:])
for g,v in sorted(G.items()):
    v=np.array(v); L.append(f'  {g:20s} n={len(v):2d}  step {np.median(v[:,0]):.2f}  ripple {np.median(v[:,1]):5.1f}  period {np.median(v[:,2]):.2f}')
L+=['','Each scan:']+[f'  {g:20s} {n:22s} step {a:.2f} ripple {b:5.1f} period {c:.2f}' for g,n,a,b,c in rows]
open('fingerprint.txt','w').write('\n'.join(L)+'\n'); print('\n'.join(L[:20+len(G)]))
