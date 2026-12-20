# Profile fits and radius-bar steps (19 Dec 2026)

Profile = radius averaged over angle at each height (the oval removed). Scripts and tables in this folder.

## 1. Arcs fit, sines do not, but that is true of every group
(`profile_fits.py/.txt`, 33 vessels.) At 15 settings, a chain of smoothly joined arcs leaves 5-20 um on most
vessels, close to a generic spline. A cosine series (harmonic-synthesiser style) leaves 40-240 um.
This holds for modern CNC-machined, modern handmade, Petrie and UnchartedX alike. So "arcs fit" says the
profiles are smooth curves made of gently curving sections; it does not point to any one method.
Vase-1 (ribs) needs its own model. Matches the user's own code of ~2023.

## 2. Radius-bar settings: no steps found (`pivot_steps.py`, `step_test.py/.txt`)
Arcs kept only if their radius agrees within 10% between 5-arc and 6-arc fits. Tested: radii, pivot
positions (r and z) for a common unit 4-50 mm; radii within a vessel for simple ratios (denominators to 4).
- UnchartedX (10 arcs): no unit, no simple ratios (p 0.64-0.78).
- Maximus Energy, Petrie: nothing.
- Modern machined pivot-r p=0.01 and modern handmade pivot-r p=0.02: with 20 tests, about one such hit is
  expected by chance, and the handmade one shows it is not a machine sign.
**No sign of stepped settings.**

## 3. But the test is weak (`step_power.txt`)
Radii are only pinned to about 5-10% (spread between 5- and 6-arc fits). With 5% error the test finds a
true 10 mm unit only 0-10% of the time, a 20 mm unit 17-57%. It would need radii known to ~1% to see a
10 mm step. So "no steps" means "none large enough to see", not "no steps".

## 4. Curvature: smooth change rather than flat stretches (`curvature.py/.txt`)
Neighbouring arcs often get nearly the same radius (Vase 76/72/67 mm; Vase-5 124/120/126 mm). Direct
curvature tracing: real profiles score a little lower on "step-likeness" than the same shapes rebuilt
from 4 true arcs (e.g. Vase-5 0.39 vs 0.61), in every group. So the curvature seems to change smoothly,
more like a template or a continuous guide than a few fixed radius-bar settings. The measure is blurred
by smoothing, so this is a lean, not a result.

## What this means for the tunable machine
- Not supported so far, but not ruled out: the data can't pin settings finely enough.
- Smooth curvature fits a template/follower (any shape, cut once) better than a few pivots; a radius bar
  whose pivot slides along a guide would also give smooth curvature.
- Better tests: (a) mechanisms that make smooth curvature with few settings, e.g. conics (string and
  pins, two settings), cycloids or involutes (rolling wheel), a sliding-pivot bar; fit those families;
  (b) get the radii to 1% by fitting sections where curvature is flat over long stretches.
