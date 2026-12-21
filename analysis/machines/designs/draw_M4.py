"""Design M4 drawing: UnchartedX-level machine. Stage 1 shaping (360-hole index, two-post guided slide following a
template); stage 2 rotary lap (shaped lap block, bow-driven turntable). Writes M4_unchartedx.svg. Jar: PV001."""
from stonevessel.paths import ANALYSIS as _A, WORK as _W
import json, numpy as np
W = _A + '/wholeprofile/'
ol = np.array(json.load(open(W + 'analyse_Vase.json'))['ref'])
hq = np.array(json.load(open(W + 'handle_bars_Vase.json'))['outline'])
out = []; A = out.append
def path(pts, **kw):
    A('<path d="M' + ' L'.join(f'{x:.1f},{y:.1f}' for x, y in pts) + '" ' + ' '.join(f'{k.replace("_","-")}="{v}"' for k, v in kw.items()) + '/>')
def text(x, y, s, size=13, anchor='start', weight='normal', fill='#222'):
    A(f'<text x="{x:.1f}" y="{y:.1f}" font-size="{size}" text-anchor="{anchor}" font-weight="{weight}" fill="{fill}">{s}</text>')
def callout(n, x, y, tx, ty):
    A(f'<line x1="{x:.1f}" y1="{y:.1f}" x2="{tx:.1f}" y2="{ty:.1f}" stroke="#c0392b"/>')
    A(f'<circle cx="{tx:.1f}" cy="{ty:.1f}" r="10" fill="#fff" stroke="#c0392b"/>'); text(tx, ty + 4.5, str(n), 12, 'middle', 'bold', '#c0392b')
def rect(x, y, w, h, fill, stroke='#7a5a30', sw=2, extra=''):
    A(f'<rect x="{x:.1f}" y="{y:.1f}" width="{w:.1f}" height="{h:.1f}" fill="{fill}" stroke="{stroke}" stroke-width="{sw}" {extra}/>')
A('<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="980" viewBox="0 0 1500 980" font-family="system-ui,Segoe UI,sans-serif">')
A('<rect width="100%" height="100%" fill="#fbfaf7"/><defs><pattern id="stone" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#d9d3c4"/><circle cx="2" cy="2" r="0.8" fill="#c2baa6"/></pattern>'
  '<pattern id="wood" width="10" height="10" patternUnits="userSpaceOnUse"><rect width="10" height="10" fill="#e8d3ad"/><path d="M0,3 Q5,1 10,3 M0,8 Q5,6 10,8" stroke="#d4b98a" fill="none"/></pattern>'
  '<pattern id="cu" width="6" height="6" patternUnits="userSpaceOnUse"><rect width="6" height="6" fill="#d89a6a"/><path d="M0,6 L6,0" stroke="#c07f4f"/></pattern>'
  '<pattern id="sand" width="5" height="5" patternUnits="userSpaceOnUse"><rect width="5" height="5" fill="#9b958a"/><circle cx="1" cy="1" r="0.7" fill="#e9dfc2"/><circle cx="3.5" cy="3" r="0.6" fill="#e9dfc2"/></pattern></defs>')
text(30, 40, 'Design M4 — UnchartedX-level machine: shape it, then lap it', 22, weight='bold')
text(30, 64, 'Stage 1 cuts the shape: the jar is turned one hole at a time and a guided tool runs down a template. Stage 2 laps it: a stone block shaped to the outline rubs the jar with fine sand while it spins. Jar: PV001, to scale.', 13, fill='#555')
zb, zt = ol[:, 1].min(), ol[:, 1].max(); rmax = ol[:, 0].max()
def base_and_jar(X, Y, k, holes=True):
    bt = Y(zb) + 30
    rect(X(-80), bt, 160 * k, 50, 'url(#stone)', '#8b8270')
    A(f'<path d="M{X(-8)},{bt} Q{X(0)},{bt+34} {X(8)},{bt}" fill="#6f6658"/>')
    rect(X(-62), bt - 18, 124 * k, 16, 'url(#wood)', '#9c7f50', 1.5)
    if holes:
        for rr in np.linspace(-58, 58, 41): A(f'<rect x="{X(rr)-1:.1f}" y="{bt-16:.1f}" width="2" height="9" fill="#6b5330"/>')
    rect(X(-46), bt - 28, 92 * k, 10, '#efe8d8', '#a99', 1)
    P = [(X(r), Y(z)) for r, z in ol] + [(X(-r), Y(z)) for r, z in ol[::-1]]
    path(P + [P[0]], fill='#c9c6bd', stroke='#555', stroke_width='2')
    for s in (1, -1): path([(X(s * r), Y(z)) for r, z in hq], fill='#b9b5aa', stroke='#555', stroke_width='1.5')
    return bt
# ================= STAGE 1 =================
k = 1.9; ox, oy = 170, 165
X = lambda r: ox + r * k; Y = lambda z: oy - z * k
text(40, 105, 'STAGE 1 — SHAPING (front view, cutting plane)', 14, weight='bold')
bt = base_and_jar(X, Y, k)
rect(X(-80), bt, 330 * k - 0, 50, 'url(#stone)', '#8b8270')     # long base
A(f'<path d="M{X(-8)},{bt} Q{X(0)},{bt+34} {X(8)},{bt}" fill="#6f6658"/>')
# two upright posts with cross-beam (frame), template between them
p1, p2 = X(rmax + 55), X(rmax + 175)
for px in (p1, p2): rect(px, Y(zt + 30), 16, bt - Y(zt + 30), 'url(#stone)', '#8b8270')
rect(p1, Y(zt + 30), p2 - p1 + 16, 14, 'url(#stone)', '#8b8270')
D = 100.0
T = [(X(D - 5), Y(ol[0, 1]))] + [(X(r + D), Y(z)) for r, z in ol] + [(X(D - 5), Y(ol[-1, 1]))]
path(T + [T[0]], fill='url(#cu)', stroke='#8a4f2a', stroke_width='2')
Hp = [(X(r + D), Y(z)) for r, z in hq]; path(Hp + [Hp[0]], fill='#f0b45a', fill_opacity='0.85', stroke='#a0601a', stroke_width='1.5')
# carriage spanning both posts, with in/out slide carrying tool and follower
zc = -20.0; i = np.argmin(abs(ol[:, 1] - zc)); rc = ol[i, 0]; cy = Y(zc)
rect(p1 - 6, cy - 22, p2 - p1 + 28, 22, 'url(#wood)', '#6b4a2b')
rect(X(rc) - 2, cy - 7, X(rmax + 190) - X(rc), 9, '#a77b4f', '#6b4a2b', 1.5)
rect(X(rc) - 3, cy - 12, 12, 18, '#b87333', '#6b4a2b', 1.5)
A(f'<line x1="{X(rc+D)}" y1="{cy+2}" x2="{X(rc+D)}" y2="{cy+14}" stroke="#222" stroke-width="4"/>')
A(f'<line x1="{X(rmax+190)}" y1="{cy-2}" x2="{X(rmax+215)}" y2="{cy-2}" stroke="#555" stroke-dasharray="3 2"/><rect x="{X(rmax+212):.1f}" y="{cy-2:.1f}" width="14" height="22" fill="#777"/>')
A(f'<line x1="{(p1+p2)/2+8:.1f}" y1="{cy-22:.1f}" x2="{(p1+p2)/2+8:.1f}" y2="{Y(zt+30)+14:.1f}" stroke="#555" stroke-dasharray="3 2"/>')
callout(1, X(-50), bt + 30, X(-75), bt + 75)
callout(2, X(55), bt - 10, X(40), bt + 75)
callout(3, p2 + 8, Y(zt + 10), p2 + 50, Y(zt + 25))
callout(4, (p1 + p2) / 2, cy - 18, (p1 + p2) / 2 - 20, cy - 60)
callout(5, X(rc) + 3, cy, X(rc) - 30, cy + 45)
callout(6, X(rc + D), cy + 14, X(rc + D) + 20, cy + 60)
callout(7, X(D + 20), Y(-80), X(D - 30), Y(-105))
callout(8, Hp[len(Hp)//2][0], Hp[len(Hp)//2][1], Hp[len(Hp)//2][0] + 35, Hp[len(Hp)//2][1] - 45)
callout(9, X(rmax + 219), cy + 20, X(rmax + 219), cy + 55)
# ================= STAGE 2 =================
k2 = 1.9; ox2, oy2 = 960, 165
X2 = lambda r: ox2 + r * k2; Y2 = lambda z: oy2 - z * k2
text(760, 105, 'STAGE 2 — LAPPING (front view)', 14, weight='bold')
bt2 = base_and_jar(X2, Y2, k2, holes=False)
rect(X2(-80), bt2, 230 * k2, 50, 'url(#stone)', '#8b8270')
A(f'<path d="M{X2(-8)},{bt2} Q{X2(0)},{bt2+34} {X2(8)},{bt2}" fill="#6f6658"/>')
# lap block: stone with face = outline over the body stretch (stops short of the lip)
sel = (ol[:, 1] < -8) & (ol[:, 1] > zb + 12); seg = ol[sel]
face = [(X2(r + 0.8), Y2(z)) for r, z in seg]; back = [(X2(rmax + 22), Y2(seg[-1, 1])), (X2(rmax + 22), Y2(seg[0, 1]))]
path(face + back + [face[0]], fill='url(#stone)', stroke='#5d564a', stroke_width='2')
path(face, fill='none', stroke='url(#sand)', stroke_width='5')
# lever pressing the block, weight
mz = seg[len(seg) // 2, 1]; lx = X2(rmax + 22); ly = Y2(mz)
A(f'<line x1="{lx}" y1="{ly}" x2="{X2(rmax+95)}" y2="{ly}" stroke="#6b4a2b" stroke-width="9" stroke-linecap="round"/>')
A(f'<line x1="{lx}" y1="{ly}" x2="{X2(rmax+95)}" y2="{ly}" stroke="#a77b4f" stroke-width="5" stroke-linecap="round"/>')
rect(X2(rmax + 95) - 8, ly, 16, bt2 - ly, 'url(#stone)', '#8b8270')
A(f'<line x1="{X2(rmax+60)}" y1="{ly}" x2="{X2(rmax+60)}" y2="{ly+70}" stroke="#555"/><rect x="{X2(rmax+60)-12:.1f}" y="{ly+70:.1f}" width="24" height="30" fill="#777"/>')
# bow drive on turntable
by = bt2 - 10
A(f'<path d="M{X2(-64)},{by} C{X2(-110)},{by-10} {X2(-150)},{by+40} {X2(-120)},{by+75}" stroke="#6b4a2b" stroke-width="6" fill="none"/>')
A(f'<line x1="{X2(-64)}" y1="{by}" x2="{X2(-120)}" y2="{by+75}" stroke="#333" stroke-width="1.2"/>')
A(f'<path d="M{X2(-62)},{by-3} L{X2(62)},{by-3}" stroke="#333" stroke-width="1.2" stroke-dasharray="4 2"/>')
callout(11, face[len(face)//3][0] + 8, face[len(face)//3][1], face[len(face)//3][0] + 70, face[len(face)//3][1] - 70)
callout(10, X2(rmax + 4), Y2(mz + 25), X2(rmax + 4) + 15, Y2(mz + 60))
callout(12, X2(rmax + 60), ly + 85, X2(rmax + 60) + 45, ly + 110)
callout(13, X2(-130), by + 40, X2(-130) - 10, by + 95)
text(X2(0), Y2(zt) - 40, 'jar spins back and forth; block slowly moved up and down', 11, 'middle', fill='#555')
# ================= text =================
Lg = [('1', 'Stone base; hard stone pivot in a worn-in socket (as M2).'),
      ('2', 'Turntable with a 360-hole index ring and a peg: one hole (1°) per pass.'),
      ('3', 'Frame: two upright stone posts and a cross-beam. Much stiffer than one post (P0).'),
      ('4', 'Carriage: slides up and down between the posts, lowered by cord; can\'t rock.'),
      ('5', 'Tool: copper scraper with sand, or bow-driven bit; small tip (≤1 mm).'),
      ('6', 'Follower pin on the same slide, pressed on the template edge.'),
      ('7', 'Template plate fixed in the frame (copper or stone).'),
      ('8', 'Hinged handle plate: swung in at the handle holes only.'),
      ('9', 'Weight on a cord keeps the follower on the template.'),
      ('10', 'Lap block: stone whose face is the outline (made on the stage-1 machine itself).'),
      ('11', 'Fine sand slurry (~20 µm grit) between block and jar.'),
      ('12', 'Weighted lever presses the block with a steady, gentle force.'),
      ('13', 'Bow and cord round the turntable: spins the jar back and forth.')]
y = 590; text(40, y - 26, 'PARTS', 14, weight='bold')
for j, (n, s) in enumerate(Lg):
    cx = 50 if j < 7 else 545; yy = y + (j if j < 7 else j - 7) * 26
    A(f'<circle cx="{cx}" cy="{yy-4}" r="9" fill="#fff" stroke="#c0392b"/>'); text(cx, yy + 0.5, n, 10.5, 'middle', 'bold', '#c0392b'); text(cx + 16, yy, s, 12)
y2 = 565; text(1000, y2, 'WHY THE LAP MATTERS', 14, weight='bold'); y2 += 22
for s in ['Stage 1 alone (M3): oval ~33 µm, out-of-round ~130 µm,', '   because 360 stops still leave small facets.',
          'The lap rubs every point of the jar many times while it spins,', '   so it averages away facets and tool marks.',
          'After the lap (M4): oval ~26 µm, out-of-round ~37 µm,', '   profile ~15 µm: the UnchartedX range.',
          'The lap cannot remove the pivot\'s wobble, so a small', '   2-per-turn oval survives: that is what we measure.',
          'Roundness is then set by grit size, not by pivot play.']:
    text(1000, y2, s, 12); y2 += 18
text(40, 950, 'Workflow: rough out → stage 1: handle plate out, one pass per hole except at the handles; plate in, passes at the handle holes → stage 2: lap the body (handles left alone) → polish → drill handle holes.', 12.5, fill='#333')
text(40, 970, 'Parts list is all ancient-feasible: stone, wood, copper, cord, sand. Hardest part: drilling 360 evenly spaced holes (lay them out by repeated halving and stepping with dividers).', 12.5, fill='#333')
A('</svg>')
open(_A + '/machines/designs/M4_unchartedx.svg', 'w').write('\n'.join(out))
