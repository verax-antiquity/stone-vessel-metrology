"""Design P2 drawing: 4:1 pantograph tracer. Writes P2_pantograph.svg.
Jar outline and handle outline from PV001 (docs/wholeprofile); template = 4x outline about the fixed pivot O."""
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
def bar(p, q, w=7, c='#a77b4f'):
    A(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="#6b4a2b" stroke-width="{w+3}" stroke-linecap="round"/>')
    A(f'<line x1="{p[0]:.1f}" y1="{p[1]:.1f}" x2="{q[0]:.1f}" y2="{q[1]:.1f}" stroke="{c}" stroke-width="{w}" stroke-linecap="round"/>')
def pin(p, r=5, c='#333'): A(f'<circle cx="{p[0]:.1f}" cy="{p[1]:.1f}" r="{r}" fill="{c}" stroke="#fff" stroke-width="1.5"/>')
A('<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="980" viewBox="0 0 1500 980" font-family="system-ui,Segoe UI,sans-serif">')
A('<rect width="100%" height="100%" fill="#fbfaf7"/><defs><pattern id="stone" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#d9d3c4"/><circle cx="2" cy="2" r="0.8" fill="#c2baa6"/></pattern>'
  '<pattern id="wood" width="10" height="10" patternUnits="userSpaceOnUse"><rect width="10" height="10" fill="#e8d3ad"/><path d="M0,3 Q5,1 10,3 M0,8 Q5,6 10,8" stroke="#d4b98a" fill="none"/></pattern>'
  '<pattern id="cu" width="6" height="6" patternUnits="userSpaceOnUse"><rect width="6" height="6" fill="#d89a6a"/><path d="M0,6 L6,0" stroke="#c07f4f"/></pattern></defs>')
text(30, 40, 'Design P2 — 4:1 pantograph tracer', 22, weight='bold')
text(30, 64, 'The operator runs a stylus along a template 4× the jar size; a parallelogram linkage moves the tool along the same path at ¼ scale, so template and hand errors shrink 4×. Concept drawing; jar and template to scale.', 13, fill='#555')
N = 4.0
zb, zt = ol[:, 1].min(), ol[:, 1].max(); rmax = ol[:, 0].max()
O = np.array([-80.0, (zb + zt) / 2])                     # fixed pivot (mm, jar coords)
k = 1.0; ox, oy = 240, 470
X = lambda p: (ox + p[0] * k, oy - p[1] * k)
big = lambda p: O + N * (np.asarray(p) - O)
text(40, 100, 'FRONT VIEW (linkage works in the cutting plane, just behind the jar axis)', 14, weight='bold')
# template board + 4x template + 4x handle plate
tmpl = np.array([big(p) for p in ol]); hbig = np.array([big(p) for p in hq])
x0 = O[0] + N * (5 - O[0]) - 10
bx, by = X((x0 - 25, tmpl[:, 1].max() + 25)); bx2, by2 = X((tmpl[:, 0].max() + 70, tmpl[:, 1].min() - 25))
A(f'<rect x="{bx:.1f}" y="{by:.1f}" width="{bx2-bx:.1f}" height="{by2-by:.1f}" fill="url(#wood)" stroke="#9c7f50" stroke-width="2" rx="4"/>')
T = [X((x0, tmpl[0, 1]))] + [X(p) for p in tmpl] + [X((x0, tmpl[-1, 1]))]
path(T + [T[0]], fill='url(#cu)', stroke='#8a4f2a', stroke_width='2')
path([X(p) for p in hbig] + [X(hbig[0])], fill='#f0b45a', fill_opacity='0.85', stroke='#a0601a', stroke_width='2')
hinge = X((tmpl[:, 0].max() - 40, hbig[:, 1].max() + 12)); pin(hinge, 5, '#555')
# base, turntable, jar
zb_s = X((0, zb))[1]
A(f'<rect x="{X((-75,0))[0]:.1f}" y="{zb_s+34:.1f}" width="{150*k:.1f}" height="60" fill="url(#stone)" stroke="#8b8270" stroke-width="2"/>')
A(f'<rect x="{X((-62,0))[0]:.1f}" y="{zb_s+20:.1f}" width="{124*k:.1f}" height="14" fill="url(#wood)" stroke="#9c7f50"/>')
for rr in np.linspace(-58, 58, 21): A(f'<rect x="{X((rr,0))[0]-1.5:.1f}" y="{zb_s+22:.1f}" width="3" height="10" fill="#6b5330"/>')
A(f'<rect x="{X((-46,0))[0]:.1f}" y="{zb_s+6:.1f}" width="{92*k:.1f}" height="14" fill="#efe8d8" stroke="#a99"/>')
P = [X(p) for p in ol] + [X((-r, z)) for r, z in ol[::-1]]
path(P + [P[0]], fill='#e7dcc4', stroke='#7d6b48', stroke_width='2')
for s in (1, -1): path([X((s * r, z)) for r, z in hq], fill='#d6c39a', stroke='#7d6b48', stroke_width='1.5')
# stand for fixed pivot: pillar from base up to O, behind jar
Os = X(O)
A(f'<rect x="{Os[0]-9:.1f}" y="{Os[1]:.1f}" width="18" height="{zb_s+34-Os[1]:.1f}" fill="url(#stone)" stroke="#8b8270" stroke-width="1.5" opacity="0.55"/>')
# linkage at one stylus position on the template
i = int(len(ol) * 0.30); Tt = ol[i]; S = big(Tt)
L = 0.62 * N * np.max(np.linalg.norm(ol - O, axis=1)) / 1.0
d = S - O; m = (O + S) / 2; h = np.sqrt(max(L**2 - (np.linalg.norm(d) / 2)**2, 1)); nrm = np.array([-d[1], d[0]]) / np.linalg.norm(d)
Ael = m + h * nrm
if Ael[1] < m[1]: Ael = m - h * nrm
B = O + (Ael - O) / N; C = Ael + (S - Ael) / N
bar(tuple(X(O)), tuple(X(O - 0.35 * (Ael - O))), 7) if False else None
Ps = {n: X(p) for n, p in dict(O=O, A=Ael, S=S, B=B, C=C, T=Tt).items()}
for n in ('O', 'A', 'S', 'B', 'C', 'T'): pass
bar(Ps['O'], Ps['A']); bar(Ps['A'], Ps['S']); bar(Ps['B'], Ps['T'], 5); bar(Ps['T'], Ps['C'], 5)
cw = X(O - 0.3 * (Ael - O)); bar(Ps['O'], cw, 6, '#8d6a44')
A(f'<rect x="{cw[0]-14:.1f}" y="{cw[1]-14:.1f}" width="28" height="28" fill="#777" stroke="#444"/>')
A(f'<line x1="{Ps["O"][0]:.1f}" y1="{Ps["O"][1]:.1f}" x2="{Ps["S"][0]:.1f}" y2="{Ps["S"][1]:.1f}" stroke="#c0392b" stroke-dasharray="5 4"/>')
for n in ('A', 'B', 'C'): pin(Ps[n])
pin(Ps['O'], 8, '#c0392b')
A(f'<rect x="{Ps["T"][0]-4:.1f}" y="{Ps["T"][1]-8:.1f}" width="14" height="16" fill="#b87333" stroke="#6b4a2b"/>')
A(f'<circle cx="{Ps["S"][0]:.1f}" cy="{Ps["S"][1]:.1f}" r="7" fill="#333"/>')
A(f'<rect x="{Ps["S"][0]+6:.1f}" y="{Ps["S"][1]-10:.1f}" width="36" height="20" rx="8" fill="#8d6a44" stroke="#5a3e22"/>')
text(Ps['O'][0] + 10, Ps['O'][1] + 22, 'O', 13, weight='bold', fill='#c0392b'); text(Ps['T'][0] - 14, Ps['T'][1] - 12, 'T', 13, weight='bold'); text(Ps['S'][0] + 2, Ps['S'][1] + 26, 'S', 13, weight='bold')
mid = ((Ps['O'][0] + Ps['S'][0]) / 2, (Ps['O'][1] + Ps['S'][1]) / 2)
text(mid[0] + 10, mid[1] + 22, 'O, T, S stay in line: OS = 4 × OT', 11, fill='#c0392b')
# callouts
callout(1, X((-40, 0))[0], zb_s + 70, X((-70, 0))[0] - 20, zb_s + 110)
callout(2, X((-55, 0))[0], zb_s + 27, X((-70, 0))[0] - 30, zb_s + 40)
callout(3, Os[0], Os[1] + 60, Os[0] - 60, Os[1] + 120)
callout(4, Ps['A'][0], Ps['A'][1], Ps['A'][0] - 40, Ps['A'][1] - 30)
callout(5, (Ps['B'][0] + Ps['T'][0]) / 2, (Ps['B'][1] + Ps['T'][1]) / 2, X((-70, 0))[0] - 10, (Ps['B'][1] + Ps['T'][1]) / 2 - 60)
callout(6, Ps['T'][0] + 10, Ps['T'][1] + 6, Ps['T'][0] + 20, Ps['T'][1] + 60)
callout(7, Ps['S'][0] + 40, Ps['S'][1], Ps['S'][0] + 80, Ps['S'][1] + 30)
tm = X(tmpl[len(tmpl) // 2]); callout(8, tm[0] - 60, tm[1], tm[0] - 40, tm[1] + 90)
callout(9, hinge[0], hinge[1], hinge[0] + 80, hinge[1] - 30)
callout(10, cw[0], cw[1] + 14, cw[0] - 10, cw[1] + 60)
Lg = [('1', 'Stone base with a hard stone pivot in a socket; jar on a 72-hole index turntable, bedded in gypsum.'),
      ('2', 'Index disc: one stop after each full-height pass (vertical milling, as in P0).'),
      ('3', 'Stone pillar carrying the fixed pivot O, set just behind the cutting plane.'),
      ('4', 'Long bars OA and AS (hardwood, ~0.5 m each), pinned at the elbow A.'),
      ('5', 'Short bars BT and TC, parallel to AS and OA: the parallelogram that keeps O, T, S in line with OS = 4·OT.'),
      ('6', 'Tool at T: copper scraper with sand, or bow-driven bit. Tip radius ≤ 1 mm for the lip and foot corners.'),
      ('7', 'Stylus S with handle: the operator runs it down the template edge. Its tip is 4× the tool tip.'),
      ('8', 'Template, 4× full size (~0.5 m tall): easy to cut and check; its errors reach the jar ÷ 4.'),
      ('9', 'Handle plate (4×) on a hinge: swung in only at the handle stops so the tool leaves the handle standing.'),
      ('10', 'Counterweight: balances the linkage and keeps every joint loaded to the same side, taking up pin play.')]
y = 150; text(900, y - 26, 'PARTS', 14, weight='bold')
for n, s in Lg:
    A(f'<circle cx="910" cy="{y-4}" r="9" fill="#fff" stroke="#c0392b"/>'); text(910, y + 0.5, n, 10.5, 'middle', 'bold', '#c0392b')
    line = ''; yy = y
    for w in s.split():
        if len(line + ' ' + w) > 78: text(926, yy, line.strip(), 12); yy += 15; line = ''
        line += ' ' + w
    text(926, yy, line.strip(), 12); y = yy + 21
y += 10; text(900, y, 'ERROR BUDGET (why it beats P0)', 14, weight='bold'); y += 22
for s in ['Template error 0.4 mm → 0.1 mm at the jar (÷4).', 'Hand wobble at S → ÷4 at the tool.',
          'Pin play: NOT reduced near the tool → needs worn-in stone pins + counterweight preload.',
          'Pivoted bars are stiffer than P0\'s long sliding bar; no single carriage to rock.',
          'With a fine-grit lap afterwards: simulated ~4 µm profile, 8–24 µm oval (ladder rung M5).',
          'Ancient feasibility: four bars and four pins; no gears, no screws.']:
    text(910, y, '• ' + s, 12); y += 18
text(30, 950, 'Workflow per jar: rough by eye → handle plate out: run the stylus down the template at every stop except handle stops → handle plate in: run it at the handle stops → lap → polish → drill handle holes.', 12.5, fill='#333')
text(30, 970, 'No settings: shape is stored in the 4× template. New shape = new template (or make the template with P1\'s radius bars at 4× size, where 0.1 mm setting errors no longer matter).', 12.5, fill='#333')
A('</svg>')
open(_A + '/machines/designs/P2_pantograph.svg', 'w').write('\n'.join(out))
