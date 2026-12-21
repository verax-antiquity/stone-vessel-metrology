"""Design P1 drawing: the radius-bar machine ('programmable' by settings). Writes P1_radius_bar.svg.
Geometry from PV001's real outline and fitted bar settings (docs/wholeprofile)."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, numpy as np
W = _A + '/wholeprofile/'
ol = np.array(json.load(open(W + 'analyse_Vase.json'))['ref'])
S = next(r for r in json.load(open(W + 'settings_fit_Vase.json')) if r['K'] == 12)
H = json.load(open(W + 'handle_bars_Vase.json'))
out = []; A = out.append
def path(pts, **kw):
    d = 'M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts)
    A(f'<path d="{d}" ' + ' '.join(f'{k.replace("_","-")}="{v}"' for k, v in kw.items()) + '/>')
def text(x, y, s, size=13, anchor='start', weight='normal', fill='#222'):
    A(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill}">{s}</text>')
def callout(n, x, y, tx, ty):
    A(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{tx:.1f}" y2="{ty:.1f}" stroke="#c0392b" stroke-width="1"/>')
    A(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="10" fill="#fff" stroke="#c0392b"/>'); text(tx, ty + 4.5, str(n), 12, 'middle', 'bold', '#c0392b')

Wd, Hd = 1500, 980
A(f'<svg xmlns="http://www.w3.org/2000/svg" width="{Wd}" height="{Hd}" viewBox="0 0 {Wd} {Hd}" font-family="system-ui,Segoe UI,sans-serif">')
A('<rect width="100%" height="100%" fill="#fbfaf7"/>')
A('<defs><pattern id="stone" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#d9d3c4"/><circle cx="2" cy="2" r="0.8" fill="#c2baa6"/><circle cx="6" cy="5" r="0.6" fill="#c2baa6"/></pattern>'
  '<pattern id="wood" width="10" height="10" patternUnits="userSpaceOnUse"><rect width="10" height="10" fill="#e8d3ad"/><path d="M0,3 Q5,1 10,3 M0,8 Q5,6 10,8" stroke="#d4b98a" fill="none"/></pattern></defs>')
text(30, 40, 'Design P1 — Radius-bar machine ("programmable" by settings)', 22, weight='bold')
text(30, 64, 'Draws the whole outline of PV001 with 12 body bars + 7 handle bars. One bar is set, its curve is cut at every stop round the jar, then the next bar is set. Concept drawing; jar to scale, machine parts indicative.', 13, fill='#555')

# ---------------- FRONT ELEVATION (looking square-on to the cutting plane) ----------------
k = 2.3; ox, oy = 330, 330           # jar axis x; rim top y (z=0)
X = lambda r: ox + r * k; Y = lambda z: oy - z * k
text(40, 100, 'FRONT VIEW (looking square-on to the cutting plane through the jar axis)', 14, weight='bold')
# pegboard behind (spans pivots r -100..110, z -125..30)
bx0, bx1, by0, by1 = X(-110), X(115), Y(35), Y(-112)
A(f'<rect x="{bx0}" y="{by0}" width="{bx1-bx0}" height="{by1-by0}" fill="url(#wood)" stroke="#9c7f50" stroke-width="2" rx="4"/>')
for gx in np.arange(-105, 115, 10):
    for gz in np.arange(-110, 35, 10):
        A(f'<circle cx="{X(gx):.1f}" cy="{Y(gz):.1f}" r="1.6" fill="#8a6d40" opacity="0.55"/>')
A(f'<line x1="{X(0)}" y1="{by0}" x2="{X(0)}" y2="{by1}" stroke="#7a3" stroke-width="1.2" stroke-dasharray="6 4"/>')
A(f'<line x1="{bx0}" y1="{Y(0)}" x2="{bx1}" y2="{Y(0)}" stroke="#7a3" stroke-width="1.2" stroke-dasharray="6 4"/>')
text(bx1 - 6, Y(0) - 5, 'rim datum line', 11, 'end', fill='#5a2'); text(X(0) + 5, by0 + 14, 'axis datum line', 11, fill='#5a2')
# base, socket, turntable, index disc
zb = ol[:, 1].min()
A(f'<rect x="{X(-75)}" y="{Y(zb)+34}" width="{150*k}" height="70" fill="url(#stone)" stroke="#8b8270" stroke-width="2"/>')
A(f'<rect x="{X(-9)}" y="{Y(zb)+30}" width="{18*k}" height="40" fill="#bfb6a0" stroke="#776" stroke-dasharray="4 3"/>')
text(X(0), Y(zb) + 92, 'stone pivot in socket (hidden)', 11, 'middle', fill='#554')
A(f'<rect x="{X(-62)}" y="{Y(zb)+20}" width="{124*k}" height="14" fill="url(#wood)" stroke="#9c7f50" stroke-width="1.5"/>')
for i, rr in enumerate(np.linspace(-58, 58, 25)): A(f'<rect x="{X(rr)-1.5:.1f}" y="{Y(zb)+22}" width="3" height="10" fill="#6b5330"/>')
A(f'<rect x="{X(-46)}" y="{Y(zb)+6}" width="{92*k}" height="14" fill="#efe8d8" stroke="#a99" />')
text(X(46) + 8, Y(zb) + 17, 'gypsum bedding', 11, fill='#776')
# jar silhouette (both halves), semi transparent
P = [(X(r), Y(z)) for r, z in ol]; Pm = [(X(-r), Y(z)) for r, z in ol[::-1]]
path(P + Pm + [P[0]], fill='#e7dcc4', fill_opacity='0.88', stroke='#7d6b48', stroke_width='2')
hq = np.array(H['outline']); path([(X(r), Y(z)) for r, z in hq], fill='#d6c39a', stroke='#7d6b48', stroke_width='1.5')
path([(X(-r), Y(z)) for r, z in hq], fill='#d6c39a', stroke='#7d6b48', stroke_width='1.5')
# all pivots as pegs; highlight the bar in use (bar 6)
for i, a in enumerate(S['arcs']):
    cx, cz = a['centre']
    if -110 < cx < 115 and -112 < cz < 35:
        A(f'<circle cx="{X(cx):.1f}" cy="{Y(cz):.1f}" r="4" fill="#5a6f8a" stroke="#fff" stroke-width="1"/>'); text(X(cx) + 6, Y(cz) - 6, f'P{i+1}', 10, fill='#456')
for j, a in enumerate(H['arcs']):
    cx, cz = a['c']
    if -110 < cx < 115 and -112 < cz < 35: A(f'<circle cx="{X(cx):.1f}" cy="{Y(cz):.1f}" r="3.2" fill="#e08a00"/>')
use = S['arcs'][5]; (pc, pz), R = use['centre'], use['R']
ang = lambda zz: np.arcsin((zz - pz) / R)
z_tool = -45.0; th = ang(z_tool); tx, tz = pc + R * np.cos(th), pz + R * np.sin(th)
# C-shaped arm: from pivot up over the rim and down to the tool (only pivot-to-tip distance matters)
arm = [(X(pc), Y(pz)), (X(pc + 15), Y(pz + 40)), (X(pc + 40), Y(15)), (X(tx + 25), Y(15)), (X(tx + 30), Y(tz + 8)), (X(tx + 3), Y(tz))]
path(arm, fill='none', stroke='#6b4a2b', stroke_width='9', stroke_linejoin='round', stroke_linecap='round', opacity='0.9')
path(arm, fill='none', stroke='#a77b4f', stroke_width='5', stroke_linejoin='round', stroke_linecap='round')
A(f'<line x1="{X(pc)}" y1="{Y(pz)}" x2="{X(tx)}" y2="{Y(tz)}" stroke="#c0392b" stroke-width="1.2" stroke-dasharray="5 4"/>')
text((X(pc) + X(tx)) / 2 - 30, (Y(pz) + Y(tz)) / 2 + 18, f'effective bar = {R:.0f} mm', 11, fill='#c0392b')
A(f'<circle cx="{X(pc)}" cy="{Y(pz)}" r="7" fill="#c0392b" stroke="#fff" stroke-width="2"/>')
# swept arc of bar 6 + stop pins at its ends
z0, z1 = use['z']; ts = np.linspace(ang(z0), ang(z1), 40)
path([(X(pc + R * np.cos(t)), Y(pz + R * np.sin(t))) for t in ts], fill='none', stroke='#2b4a6f', stroke_width='3')
for zz in (z0, z1):
    t = ang(zz); A(f'<circle cx="{X(pc + (R + 18) * np.cos(t)):.1f}" cy="{Y(pz + (R + 18) * np.sin(t)):.1f}" r="5" fill="#333"/>')
# tool head
A(f'<rect x="{X(tx)-2:.1f}" y="{Y(tz)-9:.1f}" width="16" height="18" fill="#b87333" stroke="#6b4a2b" rx="2"/>')
# next-pivot sight line (linked-bar rule): previous pivot -> joint -> next pivot
nxt = S['arcs'][6]; jz = z1; jt = ang(jz); jx, jzz = pc + R * np.cos(jt), pz + R * np.sin(jt)
A(f'<line x1="{X(pc)}" y1="{Y(pz)}" x2="{X(nxt["centre"][0])}" y2="{Y(nxt["centre"][1])}" stroke="#7a3" stroke-width="1.5" stroke-dasharray="2 3"/>')
# callouts (front)
callout(1, X(-40), Y(zb) + 70, X(-95), Y(zb) + 95)
callout(2, X(-50), Y(zb) + 27, X(-100), Y(zb) + 40)
callout(3, X(-100), Y(-100), X(-118), Y(-125))
callout(4, (arm[2][0] + arm[3][0]) / 2, Y(15), (arm[2][0] + arm[3][0]) / 2, Y(35))
callout(5, X(pc), Y(pz), X(pc) - 30, Y(pz) + 30)
t = ang(z0); callout(6, X(pc + (R + 18) * np.cos(t)), Y(pz + (R + 18) * np.sin(t)), X(95), Y(-80))
callout(7, X(tx) + 14, Y(tz), X(95), Y(-48))
callout(8, X(nxt['centre'][0]), Y(nxt['centre'][1]), X(-100), Y(-60))
callout(9, X(40), Y(-38), X(95), Y(-25))

# ---------------- PLAN VIEW ----------------
cx0, cy0, kp = 1110, 300, 1.6
text(860, 130, 'PLAN (from above)', 14, weight='bold')
Rt = 62
A(f'<circle cx="{cx0}" cy="{cy0}" r="{(Rt+14)*kp}" fill="url(#stone)" stroke="#8b8270" stroke-width="2"/>')
A(f'<circle cx="{cx0}" cy="{cy0}" r="{Rt*kp}" fill="url(#wood)" stroke="#9c7f50" stroke-width="2"/>')
for i in range(72):
    a = 2 * np.pi * i / 72; A(f'<circle cx="{cx0+(Rt-5)*kp*np.cos(a):.1f}" cy="{cy0-(Rt-5)*kp*np.sin(a):.1f}" r="{2.2 if i%2 else 2.8}" fill="#6b5330"/>')
A(f'<circle cx="{cx0+(Rt+7)*kp:.1f}" cy="{cy0}" r="5" fill="#c0392b"/>')
for hdeg in (15, 192):
    for dd in (-12, 12):
        a = np.radians(hdeg + dd); A(f'<rect x="{cx0+(Rt+1)*kp*np.cos(a)-4:.1f}" y="{cy0-(Rt+1)*kp*np.sin(a)-4:.1f}" width="8" height="8" fill="#e08a00"/>')
Rj = ol[:, 0].max()
A(f'<circle cx="{cx0}" cy="{cy0}" r="{Rj*kp}" fill="#e7dcc4" stroke="#7d6b48" stroke-width="2"/>')
A(f'<circle cx="{cx0}" cy="{cy0}" r="{22*kp}" fill="none" stroke="#7d6b48" stroke-width="1.2"/>')
for hdeg in (15, 192):
    A(f'<g transform="translate({cx0},{cy0}) rotate({-hdeg})"><rect x="{(Rj-1)*kp}" y="{-6*kp}" width="{9.3*kp}" height="{12*kp}" fill="#d6c39a" stroke="#7d6b48"/></g>')
# cutting plane line (meridian at angle 0), board offset behind, axle, tool
A(f'<line x1="{cx0-115*kp}" y1="{cy0}" x2="{cx0+120*kp}" y2="{cy0}" stroke="#c0392b" stroke-width="1" stroke-dasharray="8 5"/>')
text(cx0 - 112 * kp, cy0 - 6, 'cutting plane', 11, fill='#c0392b')
A(f'<rect x="{cx0-110*kp}" y="{cy0-(Rt+40)*kp}" width="{225*kp}" height="14" fill="url(#wood)" stroke="#9c7f50" stroke-width="2"/>')
A(f'<line x1="{cx0+pc*kp}" y1="{cy0-(Rt+40)*kp+14}" x2="{cx0+pc*kp}" y2="{cy0-(Rt+22)*kp}" stroke="#555" stroke-width="5"/>')
A(f'<circle cx="{cx0+pc*kp}" cy="{cy0}" r="5" fill="none" stroke="#c0392b" stroke-width="2"/>')
text(cx0 + pc * kp + 8, cy0 + 16, 'virtual pivot', 10, fill='#c0392b')
A(f'<path d="M{cx0+pc*kp},{cy0-(Rt+22)*kp} L{cx0+(tx+30)*kp},{cy0-(Rt+22)*kp} L{cx0+(tx+30)*kp},{cy0-6} L{cx0+(tx+4)*kp},{cy0-6}" fill="none" stroke="#a77b4f" stroke-width="6" stroke-linejoin="round"/>')
A(f'<rect x="{cx0+tx*kp:.1f}" y="{cy0-8}" width="14" height="16" fill="#b87333" stroke="#6b4a2b"/>')
callout(3, cx0 - 60 * kp, cy0 - (Rt + 40) * kp + 7, cx0 - 60 * kp, cy0 - (Rt + 52) * kp)
callout(10, cx0 + pc * kp, cy0 - (Rt + 30) * kp, cx0 + pc * kp - 34, cy0 - (Rt + 34) * kp)
callout(2, cx0 + (Rt - 5) * kp * np.cos(np.radians(-60)), cy0 - (Rt - 5) * kp * np.sin(np.radians(-60)), cx0 + 70 * kp, cy0 + 80 * kp)
a = np.radians(15 + 12); callout(11, cx0 + (Rt + 1) * kp * np.cos(a), cy0 - (Rt + 1) * kp * np.sin(a), cx0 + 92 * kp, cy0 - 60 * kp)
callout(12, cx0 + (Rt + 7) * kp, cy0, cx0 + 95 * kp, cy0 + 22)

# ---------------- legend ----------------
L = [('1', 'Stone base with a hard stone pivot in a socket (like an Egyptian door pivot).'),
     ('2', 'Turntable with index disc: 72 holes (every 5°) + an offset row for finer stops; the jar is bedded in gypsum.'),
     ('3', 'Peg board (hardwood or stone) parallel to the cutting plane, set behind the jar; grid of peg holes; scribed axis and rim datum lines.'),
     ('4', 'C-shaped swing arm with a slot and clamp: only the pivot-to-tool distance (the bar length) matters, so it loops over the rim.'),
     ('5', 'Pivot peg for the bar in use (here bar 6, 138 mm). Brought in by thin copper shims/wedges between passes until it stops cutting.'),
     ('6', 'Stop pins limit the swing to this bar\'s stretch of outline (its two hand-over points).'),
     ('7', 'Tool: copper scraper with quartz sand, or a bow/cord-driven bit (vertical milling). Its tip shape cuts the 1.4-3 mm lip and foot curves.'),
     ('8', 'Next pivot set on the sight line through the last pivot and the hand-over point (linked-bar rule: settings forgiving to 0.1-0.2 mm).'),
     ('9', 'Handles: at handle stops, extra stop pins cut short bars 6-7; handle bars H1-H7 (orange pegs) cut the handle. Holes bow-drilled later.'),
     ('10', 'Horizontal axle through the board: its line crosses the cutting plane at the virtual pivot, which may lie inside the jar.'),
     ('11', 'Handle marker pins on the turntable rim: the handle stops.'),
     ('12', 'Index peg.')]
y = 560
text(860, y - 26, 'PARTS', 14, weight='bold')
for n, s in L:
    A(f'<circle cx="870" cy="{y-4}" r="9" fill="#fff" stroke="#c0392b"/>'); text(870, y + 0.5, n, 10.5, 'middle', 'bold', '#c0392b')
    words = s.split(); line = ''; yy = y
    for w in words:
        if len(line + ' ' + w) > 88: text(886, yy, line.strip(), 12); yy += 15; line = ''
        line += ' ' + w
    text(886, yy, line.strip(), 12); y = yy + 21
text(30, 950, 'Workflow per jar: rough by eye → for each bar: set pivot peg and length, set stop pins, cut at every turntable stop → handle bars at handle stops only → rotary lap with fine sand → polish → drill handle holes.', 12.5, fill='#333')
text(30, 970, 'Settings for PV001 (from the scan): body bars 1.4–138 mm, handle bars 1.9–134 mm; 19 settings in all (each: bar length + pivot position). Simulated accuracy with linked bars: profile ~13–20 µm.', 12.5, fill='#333')
A('</svg>')
open(_A + '/machines/designs/P1_radius_bar.svg', 'w').write('\n'.join(out))
