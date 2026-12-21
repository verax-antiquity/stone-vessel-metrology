"""Design P5 drawing: batten + corner-block machine with 4:1 pantograph. Writes P5_batten.svg.
Body outline, pegs and blocks are the Vase-5 fit (docs/machines/batten/batten_blocks.py); machine parts indicative."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, math, numpy as np
B=_A + '/machines/batten/'
D=json.load(open(B+'bb_Vase-5.json')); HD=json.load(open(B+'bb_Vase-5_handle.json'))
out=[];A=out.append
def path(pts,**kw): A('<path d="M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in pts)+'" '+' '.join(f'{k.replace("_","-")}="{v}"' for k,v in kw.items())+'/>')
def rect(x,y,w,h,fill,stroke='#5a4630',sw=1.2,rx=0): A(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
def circ(x,y,r,fill,stroke='#5a4630',sw=1.2): A(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
def line(x1,y1,x2,y2,c='#5a4630',w=1.5,dash=''): A(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
def text(x,y,s,size=13,anchor='start',weight='normal',fill='#222'): A(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill}">{s}</text>')
def callout(n,x,y,tx,ty): line(x,y,tx,ty,'#c0392b',1); circ(tx,ty,10,'#fff','#c0392b',1); text(tx,ty+4.5,str(n),12,'middle','bold','#c0392b')
Wd,Hd=1700,1080
A(f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd}" height="{Hd}" viewBox="0 0 {Wd} {Hd}" font-family="system-ui,Segoe UI,sans-serif">')
A('<rect width="100%" height="100%" fill="#fbfaf7"/><defs><pattern id="stone" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#d9d3c4"/><circle cx="2" cy="2" r="0.8" fill="#c2baa6"/></pattern>'
  '<pattern id="wood" width="10" height="10" patternUnits="userSpaceOnUse"><rect width="10" height="10" fill="#e8d3ad"/><path d="M0,3 Q5,1 10,3 M0,8 Q5,6 10,8" stroke="#d4b98a" fill="none"/></pattern></defs>')
text(30,40,'Design P5 — Batten and corner-block machine with 4:1 pantograph (body outline)',22,weight='bold')
text(30,64,'Front view. The outline is set by pushing pegs into a 4x drawing and springing a thin strip against them; carved corner blocks take the bends too tight for the strip.',13,fill='#555')
text(30,82,'A pantograph stylus follows the strip and the tool cuts the jar at 1/4 size (strip and peg errors are divided by 4). Jar turned a step on the index plate after each pass. Outline, pegs, blocks: Vase-5 fit; parts indicative.',13,fill='#555')
# geometry: pivot F, tool T, stylus S = F + 4 (T - F)
Fx,Fy=90,700; k=1.3; JX,JB=330,720
jx=lambda r:JX+r*k; jy=lambda z:JB-z*k
sx=lambda r:Fx+4*(jx(r)-Fx); sy=lambda z:Fy+4*(jy(z)-Fy)
scan=np.array(D['scan']); z0=scan[:,1].min(); z1=scan[:,1].max(); rmax=scan[:,0].max()
# board
bx0,bx1=sx(0)-40,sx(rmax+14)+30; by0,by1=sy(z1)-40,sy(z0)+40
rect(bx0,by0,bx1-bx0,by1-by0,'url(#wood)',sw=2); text(bx0+10,by1+20,'drawing board: outline drawn 4x full size',12,fill='#555')
path([(sx(r),sy(z)) for r,z in scan],fill='none',stroke='#7a5a3a',stroke_width=1,stroke_dasharray='4 4')
for pc in D['pieces']:
    P=[(sx(r),sy(z)) for r,z in pc['pts']]
    if pc['kind']=='block':
        c=pc['arc']; circ(sx(c[0]),sy(c[1]),4*k*c[2],'#7a5230','#3d2810',1.5)
    else: path(P,fill='none',stroke='#2e6fd8',stroke_width=3.5)
for r,z in D['pegs']: circ(sx(r)+5,sy(z),4.5,'#333','#000',1)
hs=np.array(HD['scan']); path([(sx(r),sy(z)) for r,z in hs],fill='none',stroke='#c87a2a',stroke_width=1.5,stroke_dasharray='6 4')
text(sx(hs[:,0].max())+12,sy(100),'handle outline (dashed):',12,fill='#a05a10'); text(sx(hs[:,0].max())+12,sy(100)+16,'finished by hand afterwards,',12,fill='#a05a10'); text(sx(hs[:,0].max())+12,sy(100)+32,'not on this machine',12,fill='#a05a10')
# jar + turntable
path([(jx(r),jy(z)) for r,z in scan]+[(jx(-r),jy(z)) for r,z in scan[::-1]],fill='url(#stone)',stroke='#7a705c',stroke_width=1.5)
line(JX,jy(z1)-25,JX,JB+40,'#888',1,'6 4')
rect(JX-110,JB,220,12,'url(#wood)'); rect(JX-95,JB+12,190,22,'#cbb994')
for i in range(36):
    a=2*math.pi*i/36
    if math.sin(a)>0: x=JX+100*math.cos(a); line(x,JB+12,x,JB+20,'#5a4630',1)
rect(JX-15,JB+34,30,50,'#a89268'); rect(JX-160,JB+84,320,16,'#8a7a5a')
circ(JX+105,JB+23,5,'#c0392b','#7a0000')
# pantograph at one moment: tool on outline at z=60
zt=60; rt=float(np.interp(zt,scan[:,1],scan[:,0])); Tx,Ty=jx(rt),jy(zt); Sx,Sy=Fx+4*(Tx-Fx),Fy+4*(Ty-Fy)
# pantograph: arms F-E and E-S; short bars C-T and T-D form the parallelogram C-E-D-T (T on line F-S, FT = FS/4)
ux,uy=(Sx-Fx),(Sy-Fy); L=math.hypot(ux,uy); nx,ny=uy/L,-ux/L
E=(Fx+ux*0.5+nx*180*(1 if ny<0 else -1),Fy+uy*0.5+ny*180*(1 if ny<0 else -1))
C=(Fx+(E[0]-Fx)/4,Fy+(E[1]-Fy)/4); Dp=(Tx+E[0]-C[0],Ty+E[1]-C[1])
line(Fx,Fy,E[0],E[1],'#444',5); line(E[0],E[1],Sx,Sy,'#444',5); line(C[0],C[1],Tx,Ty,'#666',4); line(Tx,Ty,Dp[0],Dp[1],'#666',4)
line(Fx,Fy,Sx,Sy,'#999',1,'3 5')
for p in (E,C,Dp): circ(p[0],p[1],6,'#ddd','#333',1.5)
rect(Fx-30,Fy-8,60,140,'#8a7a5a'); circ(Fx,Fy,9,'#bbb','#222',2)
circ(Sx,Sy,9,'#c0392b','#600',2); circ(Tx,Ty,6,'#f5d000','#664',2)
line(Tx,Ty,Tx+40,Ty-3,'#555',3); text(Tx+44,Ty+4,'tool',12,fill='#555')
callout(1,bx0+40,sy(60),bx0-30,sy(60)-120); callout(2,sx(D['pegs'][10][0])+5,sy(D['pegs'][10][1]),bx1+30,sy(D['pegs'][10][1]))
bl=[p for p in D['pieces'] if p['kind']=='block'][0]['arc']; callout(3,sx(bl[0]),sy(bl[1]),sx(bl[0])-120,sy(bl[1])-40)
st=D['pieces'][0]['pts'][len(D['pieces'][0]['pts'])//5]; callout(4,sx(st[0]),sy(st[1]),bx1+30,sy(st[1])+40)
callout(5,Sx,Sy,Sx-70,Sy+60); callout(6,Fx,Fy,Fx-50,Fy-60); callout(7,Tx,Ty,Tx-60,Ty-70); callout(8,JX+105,JB+23,JX+180,JB+60)
# detail inset
ix,iy=30,860; rect(ix,iy,560,200,'#fff','#999',1); text(ix+10,iy+20,'Detail (plan of board edge): strip against pegs, running onto a corner block',13,weight='bold')
text(ix+420,iy+185,'corner block (carved arc)',11,'middle',fill='#555')
circ(ix+420,iy+120,46,'#7a5230','#3d2810',1.5)
A(f'<path d="M{ix+40},{iy+150} Q{ix+250},{iy+74} {ix+420},{iy+74} A46,46 0 0,1 {ix+466},{iy+120}" fill="none" stroke="#2e6fd8" stroke-width="3"/>')
for t in (0.15,0.35,0.55,0.75): 
    x=(1-t)**2*(ix+40)+2*t*(1-t)*(ix+250)+t*t*(ix+420); y=(1-t)**2*(iy+150)+2*t*(1-t)*(iy+74)+t*t*(iy+74); circ(x,y+8,5,'#333','#000',1)
text(ix+40,iy+190,'pegs every 4 mm on the 4x drawing (1 mm on the jar)',11,fill='#555'); text(ix+220,iy+60,'strip ~0.3 mm wood / 0.12 mm bronze',11,fill='#2e6fd8')
# key
kx,ky=620,890; text(kx,ky,'Parts',14,weight='bold')
for i,s in enumerate(['Drawing board, outline drawn 4x','Pegs pushed in along the line (34 for Vase-5)','Carved corner blocks for neck/lip/foot bends (2 for Vase-5)','Thin strip sprung against pegs and blocks',
  'Stylus (follows strip)','Fixed pantograph pivot','Tool: moves 1/4 of the stylus','Index plate: jar turned one step per pass']):
    text(kx,ky+20+i*18,f'{i+1}. {s}',12)
text(1060,ky,'Performance (scan fit)',14,weight='bold')
for i,s in enumerate(['Vase-5 body: 30 um rms with 34 pegs, 2 blocks','All five UnchartedX bodies: 20-40 um rms, 2-5 blocks','Peg error 0.1 mm on the board -> ~25 um on the jar (4:1)','Worst points (120-190 um) at strip/block joins','Setting up: no calculation, only a drawing','Handles: worked separately by hand']):
    text(1060,ky+20+i*18,s,12)
A('</svg>'); open('P5_batten.svg','w').write('\n'.join(out))
