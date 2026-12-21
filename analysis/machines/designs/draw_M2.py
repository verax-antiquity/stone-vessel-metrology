"""Design M2 drawing: Petrie-level machine = simplified M4: 120 notches, wooden frame and template, no lap; then hand finishing.
Writes M2_petrie.svg. Jar: PV001 outline used for comparison with M4."""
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
A('<rect width="100%" height="100%" fill="#fbfaf7"/><defs><marker id="ar" viewBox="0 0 10 10" refX="5" refY="5" markerWidth="6" markerHeight="6" orient="auto"><path d="M0,0 L10,5 L0,10 z" fill="#c0392b"/></marker><pattern id="stone" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#d9d3c4"/><circle cx="2" cy="2" r="0.8" fill="#c2baa6"/></pattern>'
  '<pattern id="wood" width="10" height="10" patternUnits="userSpaceOnUse"><rect width="10" height="10" fill="#e8d3ad"/><path d="M0,3 Q5,1 10,3 M0,8 Q5,6 10,8" stroke="#d4b98a" fill="none"/></pattern>'
  '<pattern id="cu" width="6" height="6" patternUnits="userSpaceOnUse"><rect width="6" height="6" fill="#d89a6a"/><path d="M0,6 L6,0" stroke="#c07f4f"/></pattern>'
  '<pattern id="sand" width="5" height="5" patternUnits="userSpaceOnUse"><rect width="5" height="5" fill="#9b958a"/><circle cx="1" cy="1" r="0.7" fill="#e9dfc2"/><circle cx="3.5" cy="3" r="0.6" fill="#e9dfc2"/></pattern></defs>')
text(30, 40, 'Design M2 — Petrie-level machine: a simplified M4', 22, weight='bold')
text(30, 64, 'Same idea as M4, built cheaper: wooden frame and template, 120 notches instead of 360 holes, a pushed slide, and no lap. Then the jar is finished by hand. Jar outline: PV001, for comparison.', 13, fill='#555')
zb, zt = ol[:, 1].min(), ol[:, 1].max(); rmax = ol[:, 0].max()
def base_and_jar(X, Y, k, holes=True):
    bt = Y(zb) + 30
    rect(X(-80), bt, 160 * k, 50, 'url(#stone)', '#8b8270')
    A(f'<path d="M{X(-8)},{bt} Q{X(0)},{bt+34} {X(8)},{bt}" fill="#6f6658"/>')
    rect(X(-62), bt - 18, 124 * k, 16, 'url(#wood)', '#9c7f50', 1.5)
    if holes:
        for rr in np.linspace(-58, 58, 17): A(f'<rect x="{X(rr)-1:.1f}" y="{bt-16:.1f}" width="2" height="9" fill="#6b5330"/>')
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
for px in (p1, p2): rect(px, Y(zt + 30), 16, bt - Y(zt + 30), 'url(#wood)', '#7a5a30')
rect(p1, Y(zt + 30), p2 - p1 + 16, 14, 'url(#wood)', '#7a5a30')
D = 100.0
T = [(X(D - 5), Y(ol[0, 1]))] + [(X(r + D), Y(z)) for r, z in ol] + [(X(D - 5), Y(ol[-1, 1]))]
path(T + [T[0]], fill='url(#wood)', stroke='#7a5a30', stroke_width='2')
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
# ================= STAGE 2: hand finishing =================
k2 = 1.9; ox2, oy2 = 960, 165
X2 = lambda r: ox2 + r * k2; Y2 = lambda z: oy2 - z * k2
text(760, 105, 'STAGE 2 — FINISHING BY HAND (no machine)', 14, weight='bold')
bt2 = base_and_jar(X2, Y2, k2, holes=False)
rect(X2(-80), bt2, 160 * k2, 50, 'url(#stone)', '#8b8270')
# hand-held sanding stone on the body
mz = -60.0; i2 = np.argmin(abs(ol[:, 1] - mz)); rr = ol[i2, 0]
A(f'<g transform="rotate(-12 {X2(rr):.1f} {Y2(mz):.1f})"><rect x="{X2(rr):.1f}" y="{Y2(mz)-22:.1f}" width="34" height="44" rx="6" fill="url(#stone)" stroke="#5d564a" stroke-width="2"/></g>')
A(f'<path d="M{X2(rr)+30:.1f},{Y2(mz):.1f} q40,-10 70,20" stroke="#a77b4f" stroke-width="12" fill="none" stroke-linecap="round"/>')
A(f'<path d="M{X2(rr)+5:.1f},{Y2(mz)-35:.1f} v70" stroke="#c0392b" stroke-width="1.5" marker-end="url(#ar)"/>')
# dips beside the handles (exaggerated)
for s_ in (1, -1):
    for dz in (-62, -18):
        A(f'<ellipse cx="{X2(s_*ol[np.argmin(abs(ol[:,1]-dz)),0]):.1f}" cy="{Y2(dz):.1f}" rx="5" ry="9" fill="#c0392b" opacity="0.35"/>')
callout(10, X2(rr) + 17, Y2(mz), X2(rr) + 90, Y2(mz) + 80)
callout(11, X2(ol[np.argmin(abs(ol[:,1]+18)),0]), Y2(-18), X2(rmax) + 60, Y2(-5))
callout(12, X2(0), Y2(zt) + 4, X2(0) + 60, Y2(zt) - 25)
text(X2(0), bt2 + 75, 'red patches = dips beside the handles (exaggerated)', 11, 'middle', fill='#c0392b')
# ================= text =================
Lg = [('1', 'Stone base; stone pivot in a socket, worn in with sand. Its wobble makes the oval.'),
      ('2', 'Turntable with 120 notches round the rim and a peg: one notch (3°) per pass.'),
      ('3', 'Frame: two wooden posts and a cross-beam. Wood flexes and wears: less exact than M4.'),
      ('4', 'Carriage: a wooden block pushed down between the posts by hand.'),
      ('5', 'Tool: copper scraper or flint with wet sand.'),
      ('6', 'Follower peg on the same slide, held on the template edge by hand pressure.'),
      ('7', 'Template: a wooden board cut to the outline (wears, so it is re-trued now and then).'),
      ('8', 'Handle piece: a flatter board pressed on near the handles.'),
      ('9', 'Weight on a cord (optional): helps keep the follower on the template.'),
      ('10', 'Hand sanding stone with sand: smooths the profile, rounds edges, softens tool marks.'),
      ('11', 'Dips either side of the handles: from the flatter handle piece and extra hand work there.'),
      ('12', 'Polish by hand. Nothing here can take out the oval.')]
y = 590; text(40, y - 26, 'PARTS', 14, weight='bold')
for j, (n, s_) in enumerate(Lg):
    cx = 50; yy = y + j * 24
    A(f'<circle cx="{cx}" cy="{yy-4}" r="9" fill="#fff" stroke="#c0392b"/>'); text(cx, yy + 0.5, n, 10.5, 'middle', 'bold', '#c0392b'); text(cx + 16, yy, s_, 12)
y2 = 565; text(1010, y2, 'M2 vs M4', 14, weight='bold'); y2 += 22
for s_ in ['M2 (simulated): oval ~150 µm, out-of-round ~380 µm,', '   profile ~30 µm: the Petrie range.',
          'M4: oval ~26 µm, out-of-round ~37 µm: UnchartedX.', '',
          'The differences: stone frame vs wood; 360 holes vs', '   120 notches; weighted slide vs hand; and the LAP.',
          'Hand sanding makes the profile fairer (Petrie jars', '   are 3-47 µm) but cannot fix the roundness.']:
    text(1010, y2, s_, 12); y2 += 18
text(40, 950, 'Workflow: rough out by pounding and drilling → stage 1: one pass per notch, handle piece on at the handle notches → stage 2: sand and polish by hand → drill handle holes.', 12.5, fill='#333')
text(40, 970, 'Everything here is known from early Egypt: door-pivot sockets, wooden frames, copper tools with sand. The only new idea is to put them together.', 12.5, fill='#333')
A('</svg>')
open(_A + '/machines/designs/M2_petrie.svg', 'w').write('\n'.join(out))
