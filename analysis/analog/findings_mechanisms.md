# Overnight results: mechanism curves, hand-overs and polishing (19-20 Dec 2026)

Builds on `findings_profiles.md`. Profiles are angle-averaged (oval removed). 14 vessels:
UnchartedX Vase (= PV001) and Vase-5; Maximus ME5, ME7, ME8; modern CNC M32, M33, M7; modern handmade E9, E12;
Petrie UC15606, UC4354, UC15603, UC14996. Fit errors are RMS distance in um.

## 1. Gradual hand-over between mechanisms (summing idea) - `blend_fits.py/.txt`
Four models from curvature along the profile, 4 pieces: plain arc chain; one shared blend width at every joint
(even polishing); a width per joint (summing mechanism); Euler-spiral chain (curvature changes steadily,
like a sliding pivot).
- **UnchartedX Vase:** no blending (widths 0-2 mm; blends do not improve the fit at all). Joints look abrupt.
- **UnchartedX Vase-5:** essentially no blending; the spiral fits best with 4 pieces (16 vs 26-27 um).
- **Modern CNC (M32, M33, M7), handmade E12, Maximus ME8:** wide blends, 5-25 mm, the kind CAD curves make.
- **Petrie:** small, mixed.
- **Caution 1:** the fits only half-recover planted blends (6 mm planted, 1-4 mm found), because neighbouring
  sections curve so similarly. Wide blends can be seen; narrow ones cannot.
- **Caution 2:** retried with more starts (`spiral_retry.txt`), arcs and spirals fit about equally well; the
  differences are a few um, about the fitting noise. The data can't choose between them.

## 2. Tumble polishing - `tumble_budget.py/.txt`
Calibrated by the rim-edge rounding on Vase (PV001): polishing amount beta*t ~0.15-0.19 mm^2. At that level a
tumble blurs a joint on the body over only ~0.5-0.6 mm and changes the body radius by ~2 um. So polishing
cannot noticeably throw off curve matching on the body; it acts on edges (rim, foot, handles). The wide blends
on the modern vessels would need 0.3-3 mm of polish: they are built into the shape, not polished in.

## 3. Conics (string and pins) - `conic_fits.py/.txt`
On a body window covering 40% or 60% of the profile, one conic (5 settings) fits as well as two joined arcs
(7 settings), often better, and far better than one circle. Many best fits are hyperbolas, which can also be
drawn with string and pins. This holds in every group, so it is a compact description of smooth vessel shapes,
not a sign of one method.

## 4. Rolling and unwinding curves - `rolling_fits.py/.txt`
Trochoids (point on a rolling wheel) and involutes (string off a drum) fit badly everywhere: 13-170 um, where
a conic leaves 4-21 um. They use the same point-matching fit that misled the ellipse at first, so some of this
may be fitting trouble, but the gap is large and the same in every group.

## 5. Qvist's stepped radii - `ladder_test.txt`, `qvist_arcsci_2025.md`
No vessel's fitted radii climb Qvist's (sqrt6/2)^n ladder or any other ratio ladder (0 of 17). This agrees
with ArcSci 2025, which refuted the ladder on PV001's CT scan, and with Qvist, who accepted that in Sept 2025.
Both now think PV001 is modern or reworked.

## What it adds up to
- Simple non-programmable drawing methods (radius bar, string and pins, sliding pivot) describe every
  vessel's profile to near the scanner's level with 5-15 settings. That supports the user's core claim:
  **no computer is needed to make these shapes.** It doesn't tell which method was used.
- ~~The UnchartedX vases stand out: abrupt joins vs smooth CNC hand-overs.~~ **Checked on 26 modern machined
  vessels (`blend_gain.txt`): it does not hold.** Both UnchartedX vases gain under 1% from blending, but so do
  10 of 26 machined vessels gain under 5% (median 9.5%). Two such vases out of a machined-like population would
  happen ~15% of the time. Abrupt-looking joins are common in CNC work too, so they say nothing about method.
- No support yet for a tunable machine with stepped or linked settings; the settings can't be measured finely
  enough (5-10%) to see steps. Better data (more vases, or repeat scans) is the limit, not the method.
- Tumbling is ruled out as a reason the curves fail to match: at the level the rims show, it hardly touches
  the body.

## Next
1. (done: the abrupt-joint contrast failed on 26 machined vessels.)
2. Error-budget simulations of a radius-bar and a template lathe (plan step 4).
3. Paper 3 version 2: cite ArcSci 2025 and Qvist's 2025 preface.

## 6. Lapping simulation: how round can you get with no precise reference? (lap_sim.py/.txt)
A rotating part starts 415 µm out of round. A rigid lap grinds the high spots, with random bearing play of up to 100 µm. It ends 9–57 µm out of round. The limit is set by **grit size** (5 µm grit gives ~10 µm; 50 µm grit gives ~50 µm), **not by bearing play**: 100 µm of play still gives 16 µm. A short lap (20°) is worse (62 µm); a long one (120°) is better (17 µm).
Meaning: a sloppy spindle plus fine abrasive and a long lap reaches the UnchartedX oval level (11–38 µm) without any precise part. This is a toy 2-D model, not a full machine.

## 7. Machine error budgets (machine_error_sims.py/.txt). Spec: oval 11-38 um, profile residual ~16-20 um
- **Indexed vertical milling (R 50 mm):** 150 stops per turn still leave 11 um facets; 360 stops leave 2 um. Index angle error hardly matters (0.2 deg gives 6 um). **The reach of the cut at each stop is what matters:** 5 um random reach error gives 26 um out of round, and 20 um gives 80 um. That roughness is spread over many lobes; the oval part is under 1-5 um. Our vessels' out-of-round is mostly a clean oval, so milled stops alone do not match it. A final rotary lap or turning pass (lap_sim: grit-limited, 9-27 um) would be needed after milling. This fits the user's hypothesis as "milled, then lapped round", not as milling alone.
- **Radius bar with sloppy pivot:** abrasion cuts to the deepest reach, so repeated strokes clean up the play. With 50 um play: 1 stroke gives 111 um p-p; 10 give 48; 100 give 16 um (rms 2 um). With 200 um play and 100 strokes: 36 um. Bar length barely matters. **A crude bar reaches the profile spec if worked many strokes with abrasive.**
- **Template follower:** error = template error / reduction. Reaching 20 um needs a 100 um template with a 5x pantograph reduction, or a 20 um template copied 1:1. The tip radius sets the tightest concave curve possible (rim and neck corners).
- **Overall:** every method reaches the spec only through averaging: many abrasive strokes, a lap, or a reduction linkage. None needs a precise part to begin with, and none needs computation. The oval-dominant out-of-round points to a rotary finishing step (lap or lathe), not milled stops alone.
