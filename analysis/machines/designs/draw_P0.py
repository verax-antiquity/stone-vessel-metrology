"""Design P0 drawing: template tracer (copying machine) with a swing-in handle plate. Writes P0_template_tracer.svg.
Jar outline and handle outline from PV001 (docs/wholeprofile)."""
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
A('<svg xmlns="http://www.w3.org/2000/svg" width="1500" height="980" viewBox="0 0 1500 980" font-family="system-ui,Segoe UI,sans-serif">')
A('<rect width="100%" height="100%" fill="#fbfaf7"/><defs><pattern id="stone" width="8" height="8" patternUnits="userSpaceOnUse"><rect width="8" height="8" fill="#d9d3c4"/><circle cx="2" cy="2" r="0.8" fill="#c2baa6"/></pattern>'
  '<pattern id="wood" width="10" height="10" patternUnits="userSpaceOnUse"><rect width="10" height="10" fill="#e8d3ad"/><path d="M0,3 Q5,1 10,3 M0,8 Q5,6 10,8" stroke="#d4b98a" fill="none"/></pattern>'
  '<pattern id="cu" width="6" height="6" patternUnits="userSpaceOnUse"><rect width="6" height="6" fill="#d89a6a"/><path d="M0,6 L6,0" stroke="#c07f4f"/></pattern></defs>')
text(30, 40, 'Design P0 — Template tracer (copying machine)', 22, weight='bold')
text(30, 64, 'A stylus follows a full-size template of the outline; a rigid bar carries the tool the same path on the jar. A hinged handle plate is swung over the template only at the handle stops. Concept drawing; jar to scale.', 13, fill='#555')
k = 1.8; ox, oy = 200, 330; D = 150.0          # D = fixed stylus-to-tool distance (mm)
X = lambda r: ox + r * k; Y = lambda z: oy - z * k
zb, zt = ol[:, 1].min(), ol[:, 1].max(); rmax = ol[:, 0].max()
text(40, 100, 'FRONT VIEW (cutting plane)', 14, weight='bold')
# frame: back board carrying template, post with carriage
A(f'<rect x="{X(D-20)}" y="{Y(zt+25)}" width="{(rmax+60)*k}" height="{(zt-zb+45)*k}" fill="url(#wood)" stroke="#9c7f50" stroke-width="2" rx="4"/>')
# template plate (copper/stone) = region from D-10 to outline+D
T = [(X(D - 10), Y(zt)), *[(X(r + D), Y(z)) for r, z in ol[::-1]], (X(D - 10), Y(zb))]
T = [(X(D - 10), Y(ol[0, 1]))] + [(X(r + D), Y(z)) for r, z in ol] + [(X(D - 10), Y(ol[-1, 1]))]
path(T + [T[0]], fill='url(#cu)', stroke='#8a4f2a', stroke_width='2')
# handle plate swung in (dashed hinge) : region outline_handle + D
Hp = [(X(r + D), Y(z)) for r, z in hq]
path(Hp + [Hp[0]], fill='#f0b45a', fill_opacity='0.85', stroke='#a0601a', stroke_width='2')
hz = hq[:, 1]; hinge = (X(D + 5), Y(hz.max() + 6))
A(f'<circle cx="{hinge[0]}" cy="{hinge[1]}" r="5" fill="#555"/>')
# post + carriage on right
px = X(D + rmax + 70)
A(f'<rect x="{px}" y="{Y(zt+40)}" width="22" height="{(zt-zb+75)*k}" fill="url(#stone)" stroke="#8b8270" stroke-width="2"/>')
# base + turntable + jar
A(f'<rect x="{X(-80)}" y="{Y(zb)+34}" width="{(D+rmax+175)*k}" height="60" fill="url(#stone)" stroke="#8b8270" stroke-width="2"/>')
A(f'<rect x="{X(-9)}" y="{Y(zb)+30}" width="{18*k}" height="36" fill="#bfb6a0" stroke="#776" stroke-dasharray="4 3"/>')
A(f'<rect x="{X(-62)}" y="{Y(zb)+20}" width="{124*k}" height="14" fill="url(#wood)" stroke="#9c7f50" stroke-width="1.5"/>')
for rr in np.linspace(-58, 58, 25): A(f'<rect x="{X(rr)-1.5:.1f}" y="{Y(zb)+22}" width="3" height="10" fill="#6b5330"/>')
A(f'<rect x="{X(-46)}" y="{Y(zb)+6}" width="{92*k}" height="14" fill="#efe8d8" stroke="#a99"/>')
P = [(X(r), Y(z)) for r, z in ol]; Pm = [(X(-r), Y(z)) for r, z in ol[::-1]]
path(P + Pm + [P[0]], fill='#e7dcc4', stroke='#7d6b48', stroke_width='2')
for s in (1, -1): path([(X(s * r), Y(z)) for r, z in hq], fill='#d6c39a', stroke='#7d6b48', stroke_width='1.5')
# tracer bar at z_cut: tool on jar, stylus on template, both on one rigid bar
zc = -10.0; i = np.argmin(abs(ol[:, 1] - zc)); rc = ol[i, 0]
by = Y(zc)
A(f'<rect x="{X(rc)-4}" y="{by-26}" width="{px - X(rc) + 30}" height="12" fill="#a77b4f" stroke="#6b4a2b" rx="3"/>')
A(f'<rect x="{px-8}" y="{by-40}" width="40" height="40" fill="url(#wood)" stroke="#6b4a2b" stroke-width="2" rx="3"/>')   # carriage
A(f'<rect x="{X(rc)-2}" y="{by-16}" width="14" height="18" fill="#b87333" stroke="#6b4a2b"/>')                   # tool
A(f'<line x1="{X(rc+D)}" y1="{by-14}" x2="{X(rc+D)}" y2="{by+4}" stroke="#333" stroke-width="4"/><circle cx="{X(rc+D)}" cy="{by+4}" r="4" fill="#333"/>')  # stylus
# weight cord pulling bar toward jar
A(f'<line x1="{X(rc)-4}" y1="{by-20}" x2="{X(-75)}" y2="{by-20}" stroke="#555" stroke-dasharray="3 2"/>')
A(f'<circle cx="{X(-75)}" cy="{by-20}" r="7" fill="none" stroke="#555" stroke-width="2"/>')
A(f'<line x1="{X(-75)-7}" y1="{by-20}" x2="{X(-75)-7}" y2="{by+60}" stroke="#555"/><rect x="{X(-75)-17}" y="{by+60}" width="20" height="26" fill="#777"/>')
# lifting cord from carriage to top pulley
A(f'<line x1="{px+11}" y1="{by-40}" x2="{px+11}" y2="{Y(zt+40)}" stroke="#555" stroke-dasharray="3 2"/>')
text((X(rc) + X(rc + D)) / 2, by - 32, f'fixed {D:.0f} mm', 11, 'middle', fill='#c0392b')
callout(1, X(-30), Y(zb) + 70, X(-75), Y(zb) + 105)
callout(2, X(-55), Y(zb) + 27, X(-95), Y(zb) + 45)
callout(3, X(D + rmax + 30), Y(zt + 10), X(D + rmax + 30), Y(zt + 32))
callout(4, X(D + 20), Y(-60), X(D - 40), Y(-95))
callout(5, hinge[0], hinge[1], X(D - 40), Y(-25))
callout(6, X(rc) + 7, by + 2, X(rc) - 20, by + 40)
callout(7, X(rc + D), by + 4, X(rc + D) + 25, by + 40)
callout(8, (X(rc) + px) / 2 + 60, by - 20, (X(rc) + px) / 2 + 60, by - 60)
callout(9, px + 11, by - 20, px + 60, by - 50)
callout(10, X(-75) - 7, by + 73, X(-95), by + 120)
# ---------- PLAN ----------
cx0, cy0, kp = 980, 300, 1.15
text(830, 130, 'PLAN (from above)', 14, weight='bold')
A(f'<circle cx="{cx0}" cy="{cy0}" r="{76*kp}" fill="url(#stone)" stroke="#8b8270" stroke-width="2"/><circle cx="{cx0}" cy="{cy0}" r="{62*kp}" fill="url(#wood)" stroke="#9c7f50" stroke-width="2"/>')
for j in range(72):
    a = 2 * np.pi * j / 72; A(f'<circle cx="{cx0+57*kp*np.cos(a):.1f}" cy="{cy0-57*kp*np.sin(a):.1f}" r="2.2" fill="#6b5330"/>')
for hdeg in (90, 270):
    for dd in (-12, 12):
        a = np.radians(hdeg + dd); A(f'<rect x="{cx0+63*kp*np.cos(a)-4:.1f}" y="{cy0-63*kp*np.sin(a)-4:.1f}" width="8" height="8" fill="#e08a00"/>')
A(f'<circle cx="{cx0}" cy="{cy0}" r="{rmax*kp}" fill="#e7dcc4" stroke="#7d6b48" stroke-width="2"/>')
for hdeg in (90, 270):
    A(f'<g transform="translate({cx0},{cy0}) rotate({-hdeg})"><rect x="{(rmax-1)*kp}" y="{-6*kp}" width="{9.3*kp}" height="{12*kp}" fill="#d6c39a" stroke="#7d6b48"/></g>')
A(f'<line x1="{cx0-90*kp}" y1="{cy0}" x2="{cx0+(D+rmax+100)*kp}" y2="{cy0}" stroke="#c0392b" stroke-dasharray="8 5"/>')
text(cx0 - 88 * kp, cy0 - 6, 'cutting plane', 11, fill='#c0392b')
tb = cy0 - 22                                                  # template plate edge-on, just behind plane
A(f'<rect x="{cx0+(D-10)*kp}" y="{tb-8}" width="{(rmax+10)*kp}" height="8" fill="url(#cu)" stroke="#8a4f2a"/>')
A(f'<rect x="{cx0+(D-20)*kp}" y="{tb-22}" width="{(rmax+60)*kp}" height="14" fill="url(#wood)" stroke="#9c7f50"/>')
A(f'<rect x="{cx0+(rc)*kp}" y="{cy0-5}" width="{(D+rmax+70-rc)*kp+20}" height="10" fill="#a77b4f" stroke="#6b4a2b"/>')
A(f'<rect x="{cx0+(rc)*kp}" y="{cy0-7}" width="12" height="14" fill="#b87333" stroke="#6b4a2b"/>')
A(f'<line x1="{cx0+(rc+D)*kp}" y1="{cy0-5}" x2="{cx0+(rc+D)*kp}" y2="{tb}" stroke="#333" stroke-width="3"/>')
pxp = cx0 + (D + rmax + 70) * kp
A(f'<rect x="{pxp}" y="{cy0-11}" width="22" height="22" fill="url(#stone)" stroke="#8b8270" stroke-width="2"/>')
callout(2, cx0 + 57 * kp * np.cos(-1), cy0 + 57 * kp * np.sin(1), cx0 + 70 * kp, cy0 + 95 * kp)
callout(4, cx0 + (D + 30) * kp, tb - 4, cx0 + (D + 30) * kp, tb - 50)
callout(7, cx0 + (rc + D) * kp, tb + 4, cx0 + (rc + D) * kp + 30, cy0 + 45)
callout(11, cx0 + 63 * kp * np.cos(np.radians(102)), cy0 - 63 * kp * np.sin(np.radians(102)), cx0 - 70 * kp, cy0 - 80 * kp)
L = [('1', 'Stone base with a hard stone pivot in a socket.'),
     ('2', 'Turntable with 72-hole index disc; jar bedded in gypsum. Turned one stop after each full-height pass.'),
     ('3', 'Upright post (stone or hardwood) with a pulley at the top; the carriage is lowered/raised by cord, so each pass runs top to bottom (vertical milling).'),
     ('4', 'Template: full-size copper or stone plate cut to the jar outline (made once, e.g. by the radius bars of P1 or by hand and lapped true).'),
     ('5', 'Handle plate on a hinge: swung over the template at the handle stops only, so the stylus rides out and the tool leaves the handle standing.'),
     ('6', 'Tool: copper scraper with sand, or bow-driven bit. Its tip radius limits the sharp lip and foot corners (≤1 mm tip needed).'),
     ('7', 'Stylus (same tip shape as the tool) pressed against the template edge.'),
     ('8', 'Rigid tracer bar: tool and stylus a fixed distance apart, so the tool copies the template exactly.'),
     ('9', 'Carriage: slides up and down the post, and lets the bar slide in and out.'),
     ('10', 'Weight on a cord pulls the bar toward the jar, keeping the stylus on the template.'),
     ('11', 'Handle marker pins on the turntable: tell the worker when to swing the handle plate in.')]
y = 560; text(830, y - 26, 'PARTS', 14, weight='bold')
for n, s in L:
    A(f'<circle cx="840" cy="{y-4}" r="9" fill="#fff" stroke="#c0392b"/>'); text(840, y + 0.5, n, 10.5, 'middle', 'bold', '#c0392b')
    line = ''; yy = y
    for w in s.split():
        if len(line + ' ' + w) > 92: text(856, yy, line.strip(), 12); yy += 15; line = ''
        line += ' ' + w
    text(856, yy, line.strip(), 12); y = yy + 21
text(30, 950, 'Workflow per jar: rough by eye → handle plate out: pass at every stop except handle stops → handle plate in: pass at handle stops → lap with fine sand → polish → drill handle holes.', 12.5, fill='#333')
text(30, 970, 'No settings at all: the shape is stored in the template. New shape = new template. Accuracy set by template accuracy, stylus wear and the lap; simulated M3/M4 level: profile ~15 µm, oval ~26–33 µm.', 12.5, fill='#333')
A('</svg>')
open(_A + '/machines/designs/P0_template_tracer.svg', 'w').write('\n'.join(out))
