"""Design P6b drawing: fixed-pivot arc-knob machine. Writes P6_arc_knob.svg. Pivots and arms: Vase-5 fit (docs/machines/arcknob)."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, math
D=json.load(open(_A + '/machines/arcknob/p6b_vase5.json'))
out=[];A=out.append
def path(P,**kw): A('<path d="M'+' L'.join(f'{a:.1f},{b:.1f}' for a,b in P)+'" '+' '.join(f'{k.replace("_","-")}="{v}"' for k,v in kw.items())+'/>')
def rect(x,y,w,h,f,s='#5a4630',sw=1.2): A(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{f}" stroke="{s}" stroke-width="{sw}"/>')
def circ(x,y,r,f,s='#5a4630',sw=1.2): A(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{f}" stroke="{s}" stroke-width="{sw}"/>')
def line(a,b,c,d,col='#5a4630',w=1.5,dash=''): A(f'<line x1="{a:.1f}" y1="{b:.1f}" x2="{c:.1f}" y2="{d:.1f}" stroke="{col}" stroke-width="{w}"'+(f' stroke-dasharray="{dash}"' if dash else '')+'/>')
def text(x,y,s,size=13,anchor='start',weight='normal',fill='#222'): A(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill}">{s}</text>')
col=['#e6194b','#3cb44b','#c9a800','#4363d8','#f58231','#911eb4','#1fa3a3','#f032e6']
W,H=1700,1080
A(f'<svg xmlns="http://www.w3.org/2000/svg" width="{W}" height="{H}" viewBox="0 0 {W} {H}" font-family="system-ui,Segoe UI,sans-serif"><rect width="100%" height="100%" fill="#fbfaf7"/>')
A('<defs><pattern id="wood" width="10" height="10" patternUnits="userSpaceOnUse"><rect width="10" height="10" fill="#e8d3ad"/><path d="M0,3 Q5,1 10,3 M0,8 Q5,6 10,8" stroke="#d4b98a" fill="none"/></pattern><pattern id="stone" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#d9d3c4"/><circle cx="2" cy="2" r="0.8" fill="#c2baa6"/></pattern></defs>')
text(30,40,'Design P6b — Fixed-pivot arc-knob machine (settings as knobs; body outline)',22,weight='bold')
text(30,64,'Front view of the pivot board (built 4x; drawn here at jar scale x 4.4). Each arc of the outline is one arm on its own pivot. Knobs per arm: pivot across, pivot up (cross-slides with scales) and arm length.',13,fill='#555')
text(30,82,'A height rod with 7 stops hands the tool from each arm to the next; a 4:1 pantograph (as P5) carries the tool to the jar. Pivots and arms: Vase-5 fit, 24 knobs. Parts indicative.',13,fill='#555')
xs=[a['c'][0] for a in D['arcs']]+[p[0] for a in D['arcs'] for p in a['pts']]; zs=[a['c'][1] for a in D['arcs']]+[p[1] for a in D['arcs'] for p in a['pts']]
X0,Z1=min(xs)-10,max(zs)+10; K=4.4; bx=lambda r:90+(r-X0)*K; bz=lambda z:120+(Z1-z)*K
rect(bx(X0+2),bz(Z1-2),(max(xs)-X0+6)*K,(Z1-min(zs)+4)*K,'url(#wood)',sw=2)
path([(bx(r),bz(z)) for r,z in D['scan']],fill='none',stroke='#7a5a3a',stroke_width=1,stroke_dasharray='4 4')
for i,a in enumerate(D['arcs']):
    cx,cz=bx(a['c'][0]),bz(a['c'][1]); P=[(bx(r),bz(z)) for r,z in a['pts']]
    m=P[len(P)//2]; line(cx,cz,m[0],m[1],col[i],2.5 if a['R']<60 else 1.8,'' if i==4 else '7 4')
    path(P,fill='none',stroke=col[i],stroke_width=4)
    rect(cx-22,cz-5,44,10,'#bfa57a'); rect(cx-5,cz-22,10,44,'#bfa57a'); circ(cx,cz,7,col[i],'#222',1.5)
    text(cx+10,cz-12,f'{i+1}',14,weight='bold'); text(cx+10,cz+20,f'R {a["R"]:.1f}',11,fill='#444')
# height rod with stops
hx=bx(max(xs))+70; line(hx,bz(Z1-2),hx,bz(min(zs)+2),'#555',6)
for a in D['arcs'][1:]:
    z=a['pts'][0][1]; line(hx-12,bz(z),hx+12,bz(z),'#c0392b',4)
text(hx+18,bz(Z1-10),'height rod: one stop per hand-over',12,fill='#c0392b')
# jar small
JX,JB=1450,780; js=2.2
path([(JX+r*js,JB-z*js) for r,z in D['scan']]+[(JX-r*js,JB-z*js) for r,z in D['scan'][::-1]],fill='url(#stone)',stroke='#7a705c',stroke_width=1.5)
rect(JX-140,JB,280,12,'url(#wood)'); rect(JX-120,JB+12,240,20,'#cbb994'); text(JX,JB+55,'jar on index plate (tool via 4:1 pantograph)',12,'middle',fill='#555')
# detail: knob
ix,iy=1230,140; rect(ix,iy,440,250,'#fff','#999',1); text(ix+10,iy+20,'Detail: one arm (3 knobs)',13,weight='bold')
rect(ix+40,iy+60,200,18,'#bfa57a'); rect(ix+130,iy+40,18,140,'#bfa57a')
for k in range(11): line(ix+40+k*20,iy+78,ix+40+k*20,iy+86,'#333',1); line(ix+148,iy+40+k*14,ix+156,iy+40+k*14,'#333',1)
circ(ix+139,iy+69,8,'#4363d8','#222',1.5); line(ix+139,iy+69,ix+400,iy+150,'#444',6); circ(ix+400,iy+150,6,'#f33','#600')
rect(ix+300,iy+118,60,18,'#ddd','#555'); text(ix+20,iy+205,'1 pivot across (scale) · 2 pivot up (scale) · 3 arm length (slide clamp)',11,fill='#444')
text(ix+20,iy+225,'set each to ~0.1 mm on the 4x board = 25 µm on the jar',11,fill='#444')
# key + results
kx,ky=60,900; text(kx,ky,'How it runs',14,weight='bold')
for i,s in enumerate(['Turn knobs to the design: 8 arms x (pivot across, pivot up, length) = 24 numbers, no drawing needed',
  'Tool starts on arm 1 at the foot; raising the carriage swings it along its arc',
  'At each stop on the height rod the tool is handed to the next arm (arcs meet with matching slope)',
  'Pantograph copies the board path to the jar at 1/4; jar turned a step; repeat']): text(kx,ky+22+i*19,f'{i+1}. {s}',12)
text(1000,ky,'Performance (simulated, jar)',14,weight='bold')
for i,s in enumerate(['Vase-5: 24 µm rms perfect; 41 µm with 0.1 mm board errors; 70 µm with 0.2 mm',
  'PV001 (10 arms, 30 knobs): 68 / 77 / 97 µm','Vase-2: 48 / 60 / 84 µm   Vase-3: 58 / 68 / 90 µm',
  'Errors stay in their own arc (each set from its own pivot)','Compare steered trolley (adds up turning): 170-1300 µm']): text(1000,ky+22+i*19,s,12)
A('</svg>'); open('P6_arc_knob.svg','w').write('\n'.join(out))
