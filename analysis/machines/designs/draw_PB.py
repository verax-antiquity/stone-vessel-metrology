"""Design P4 drawing: peg-board cam-summing machine (whole outline + handles). Writes P4_peg_board.svg.
Jar outline and handle are PV001's real scan; lane peg runs are the fitted settings (docs/machines/cams). Machine parts indicative."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, math, numpy as np
W=_A + '/wholeprofile/'; C=_A + '/machines/cams/'
ol=np.array(json.load(open(W+'analyse_Vase.json'))['ref']); ho=np.array(json.load(open(W+'handle_bars_Vase.json'))['outline'])
def lanes(p,n,off):
    return sorted([(p[off+3*i],p[off+3*i+1],math.exp(p[off+3*i+2])) for i in range(n)],key=lambda d:d[1])
R=lanes(json.load(open(C+'two_axis_fit.json'))['12']['r'],12,1)
Z=lanes(json.load(open(C+'two_axis_ramp.json'))['12']['z'],12,2)
Hh=lanes(json.load(open(C+'handle_lanes.json'))['10']['h'],10,0)
out=[];A=out.append
def path(pts,**kw):
    A('<path d="M'+' L'.join(f'{x:.1f},{y:.1f}' for x,y in pts)+'" '+' '.join(f'{k.replace("_","-")}="{v}"' for k,v in kw.items())+'/>')
def rect(x,y,w,h,fill,stroke='#5a4630',sw=1.2,rx=0): A(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" rx="{rx}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
def circ(x,y,r,fill,stroke='#5a4630',sw=1.2): A(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="{r:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}"/>')
def line(x1,y1,x2,y2,c='#5a4630',w=1.5,dash=''): A(f'<line x1="{x1:.1f}" y1="{y1:.1f}" x2="{x2:.1f}" y2="{y2:.1f}" stroke="{c}" stroke-width="{w}" {"stroke-dasharray=%s"%chr(34)+dash+chr(34) if dash else ""}/>')
def text(x,y,s,size=13,anchor='start',weight='normal',fill='#222'): A(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill}">{s}</text>')
def callout(n,x,y,tx,ty):
    line(x,y,tx,ty,'#c0392b',1); circ(tx,ty,10,'#fff','#c0392b',1); text(tx,ty+4.5,str(n),12,'middle','bold','#c0392b')
Wd,Hd=1700,1080
A(f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd}" height="{Hd}" viewBox="0 0 {Wd} {Hd}" font-family="system-ui,Segoe UI,sans-serif">')
A('<rect width="100%" height="100%" fill="#fbfaf7"/><defs><pattern id="stone" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#d9d3c4"/><circle cx="2" cy="2" r="0.8" fill="#c2baa6"/></pattern>'
  '<pattern id="wood" width="10" height="10" patternUnits="userSpaceOnUse"><rect width="10" height="10" fill="#e8d3ad"/><path d="M0,3 Q5,1 10,3 M0,8 Q5,6 10,8" stroke="#d4b98a" fill="none"/></pattern></defs>')
text(30,40,'Design P4 — Peg-board cam-summing machine (whole outline, lip and handles; 34 discs)',22,weight='bold')
text(30,64,'Front view. One crank drives everything: it slides the programme board past a fixed row of discs, and raises the carriage steadily. Pegs in the board turn each disc half a turn; the discs push stacked slides whose sums set the tool.',13,fill='#555')
text(30,82,'Concept drawing: jar, handle and peg runs from PV001 scan and fits; machine parts indicative, not to scale.',13,fill='#555')
# ---------- jar on turntable ----------
k=2.6; jx=lambda r:300+r*k; jy=lambda z:620-(z+121)*k*0.0-(z+121)*k
X0=300
P=[(jx(r),jy(z)) for r,z in ol]; path(P+[(jx(-r),jy(z)) for r,z in ol[::-1]],fill='url(#stone)',stroke='#7a705c',stroke_width=1.5)
path([(jx(r),jy(z)) for r,z in ho],fill='none',stroke='#c87a2a',stroke_width=2,stroke_dasharray='5 3')
path([(jx(-r),jy(z)) for r,z in ho],fill='none',stroke='#c87a2a',stroke_width=2,stroke_dasharray='5 3')
line(X0,jy(0)-30,X0,jy(-121)+60,'#888',1,'6 4')
yb=jy(-121); rect(X0-170,yb,340,16,'url(#wood)'); rect(X0-150,yb+16,300,26,'#cbb994')
for i in range(36):
    a=2*math.pi*i/36; x=X0+160*math.cos(a)
    if math.sin(a)>0: line(x,yb+16,x,yb+24,'#5a4630',1)
for xx in (X0-150,X0+150): circ(xx,yb+30,5,'#c87a2a','#7a3d00')
rect(X0-20,yb+42,40,60,'#a89268'); rect(X0-200,yb+102,400,18,'#8a7a5a')
text(X0,yb+138,'turntable with index notches; orange pins mark the handle stops',12,'middle',fill='#555')
# ---------- carriage post ----------
PX=720; rect(PX,150,26,yb-130+102-20,'url(#wood)')
zc=-45; ty=jy(zc); rt=float(np.interp(zc,ol[:,1],ol[:,0]))
rect(PX-30,ty-28,86,56,'#e8d3ad'); text(PX+13,ty-34,'carriage',11,'middle',fill='#555')
rect(jx(rt)+18,ty-6,PX-30-jx(rt)-18,12,'#b8955e'); path([(jx(rt),ty),(jx(rt)+20,ty-9),(jx(rt)+20,ty+9),(jx(rt),ty)],fill='#7a4b1e',stroke='#3d2610')
for yy in range(170,int(yb)-10,14): line(PX+26,yy,PX+33,yy+7,'#5a4630',1)
# ---------- board + bridge ----------
BX,BY,BW,BH=830,560,720,150
rect(BX-20,BY+BH+4,BW+40,10,'#8a7a5a'); rect(BX-20,BY-14,BW+40,10,'#8a7a5a')
rect(BX,BY,BW,BH,'url(#wood)')
groups=[(R,'#1a9e4a','#d62828','R'),(Z,'#1a9e4a','#d62828','Z'),(Hh,'#e07b1a','#8e44ad','H')]
lane_h=BH/36; i=0; disc_y={}
scale=BW/180
for gi,(L,ca,cs,lab) in enumerate(groups):
    for j,(a,t0,w) in enumerate(L):
        y=BY+4+i*lane_h+lane_h/2; line(BX,y,BX+BW,y,'#d8c4a0',0.8)
        x0=BX+30+t0*scale; x1=x0+w*scale
        for x in np.arange(max(BX+2,x0),min(BX+BW-2,x1),4.5): rect(x,y-1.3,2.6,2.6,ca if a>=0 else cs,'none',0)
        disc_y[(lab,j)]=y; i+=1
    i+=1
text(BX,BY+BH+34,'PROGRAMME BOARD: 34 slotted lanes; each lane holds one clamped run of pegs (green/orange add, red/purple subtract)',12,fill='#333')
text(BX,BY+BH+50,'← board slides this way on rails; its travel = distance along the outline (≈136 mm, geared up ×3 for longer, finer peg runs)',12,fill='#555')
# bridge with disc rows above board
GX=BX+BW*0.42; rect(GX-60,170,120,BY-14-170,'#cbb994')
text(GX,160,'fixed bridge',11,'middle',fill='#555')
rows=[('R',12,'#d8c39a',200),('Z',12,'#d8c39a',300),('H',10,'#f3c58a',400)]
for lab,n,f,y0 in rows:
    for j in range(n):
        x=GX-55+j*10; circ(x,y0,4.5,f,'#6b4c2a',0.9)
    text(GX+70,y0+4,{'R':'R discs ×12 → radius stack','Z':'Z discs ×12 → height stack','H':'H discs ×10 on lift lever'}[lab],12,fill='#333')
# drive shafts from discs down to board (cage gears)
for xx in (GX-50,GX-5,GX+40): line(xx,410,xx,BY,'#7a6040',1.2,'3 3')
text(GX-60,BY-22,'cage gears on long shafts reach their lanes',11,fill='#555')
# H lift lever
line(GX+60,400,GX+150,430,'#7a3d00',3); circ(GX+150,430,4,'#c87a2a','#7a3d00'); text(GX+160,440,'lift lever',11,fill='#7a3d00')
# summing stacks output rods
line(GX-60,200,PX+56,200,'#4a3a28',3); text(PX+70,192,'radius rod (sum of R, + H at handle stops)',11,fill='#333')
line(PX+56,200,PX+56,ty-28,'#4a3a28',3); line(PX+56,ty-12,PX+56,ty-12,'#4a3a28',3)
path([(PX+56,ty-28),(PX+56,ty-4),(PX+40,ty)],fill='none',stroke='#4a3a28',stroke_width=3)
line(GX-60,300,PX+40,300,'#2a4a6a',3); line(PX+40,300,PX+40,ty-28,'#2a4a6a',3,'6 3')
text(PX+70,312,'height rod (Z sum) moves the carriage nut',11,fill='#2a4a6a')
# crank + steady rise
circ(BX+BW+40,BY+BH/2,26,'#cbb994'); line(BX+BW+40,BY+BH/2,BX+BW+62,BY+BH/2-14,'#4a3a28',4); circ(BX+BW+62,BY+BH/2-14,5,'#4a3a28')
text(BX+BW+40,BY+BH/2+46,'crank',12,'middle',weight='bold')
path([(BX+BW+40,BY+BH/2-26),(BX+BW+40,130),(PX+13,130),(PX+13,150)],fill='none',stroke='#7a6040',stroke_width=2,stroke_dasharray='8 4')
text(PX+80,124,'gear train: same crank raises the carriage steadily (0.82 mm per mm of board)',11,fill='#555')
# ---------- detail inset ----------
IX,IY=830,800; rect(IX,IY,700,220,'#fff','#bbb',1,6)
text(IX+14,IY+22,'DETAIL: one lane',13,weight='bold')
rect(IX+20,IY+150,420,18,'url(#wood)')
for x in range(150,290,9): rect(IX+x,IY+144,5,8,'#1a9e4a','#0b5e2a',0.6)
text(IX+20,IY+186,'board lane: slot + clamped pegs (one run). Start set by test cut + shim; length = one half turn',11,fill='#555')
cx,cy=IX+220,IY+118; circ(cx,cy,24,'#f3ead8','#6b4c2a'); 
for a in range(0,360,30): circ(cx+20*math.cos(math.radians(a)),cy+20*math.sin(math.radians(a)),2,'#6b4c2a','#6b4c2a',0.5)
text(cx-100,cy+4,'cage gear',11,fill='#555')
line(cx,cy,cx,IY+62,'#7a6040',2); circ(cx,IY+50,16,'#d8c39a','#6b4c2a'); circ(cx+6,IY+50,2.5,'#222','#222')
text(cx-110,IY+46,'round disc set',11,fill='#555'); text(cx-110,IY+60,'off-centre (cam)',11,fill='#555')
rect(cx+16,IY+40,170,20,'#e8d3ad'); text(cx+100,IY+54,'slide → next layer',11,'middle')
path([(cx-14,IY+82),(cx-4,IY+72),(cx+6,IY+82)],fill='none',stroke='#c0392b',stroke_width=2); text(cx-200,IY+84,'spring detent: 0° / 180°',11,fill='#c0392b')
text(IX+470,IY+50,'Subtracting disc: set at 180°,',11,fill='#333'); text(IX+470,IY+66,'full push at start, falls away.',11,fill='#333')
text(IX+470,IY+92,'Each disc rides on the slide',11,fill='#333'); text(IX+470,IY+108,'below; a weight takes up play.',11,fill='#333')
text(IX+470,IY+134,'Tolerances (simulated):',11,weight='bold'); text(IX+470,IY+150,'peg start ±0.05 mm, detent ±2°,',11); text(IX+470,IY+166,'disc offset ±10 µm → ~24 µm',11)
# callouts
callout(1,X0,yb+30,140,yb+70); callout(2,jx(46),jy(-40),180,300); callout(3,PX+13,ty,640,260)
callout(4,GX,250,GX-140,250); callout(5,BX+300,BY+80,BX+60,BY-40); callout(6,BX+BW+40,BY+BH/2,BX+BW+40,BY-50)
L_=[('1','Turntable, notched index; handle-stop pins flip the H lever.'),('2','PV001 to scale; dashed orange = handle outline.'),
    ('3','Carriage: steady rise + Z sum; tool arm moved by R (+H) sum.'),('4','Fixed bridge: 34 discs in three summing stacks.'),
    ('5','Programme board: pegs = the design. Move pegs → new jar.'),('6','Crank: one input times everything.')]
for n,(a,b) in enumerate(L_): circ(48,800+n*30,10,'#fff','#c0392b',1); text(48,804.5+n*30,a,12,'middle','bold','#c0392b'); text(66,804+n*30,b,12.5)
text(30,1045,'Simulated fit to the PV001 scan: radius 19 µm rms, height 18 µm, handle 14 µm (37 µm max). Finishing (lapping, sand rounding, handle holes) is done afterwards.',12.5,fill='#333')
text(30,1065,'Ancient parts only: wood, bronze pins and wire, round discs, a crank. No template of the jar exists anywhere; the shape lives in where the pegs are clamped.',12.5,fill='#333')
A('</svg>'); open(_A + '/machines/designs/P4_peg_board.svg','w').write('\n'.join(out))
