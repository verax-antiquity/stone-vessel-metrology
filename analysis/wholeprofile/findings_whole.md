# The whole outer outline of PV001 ("Vase") from one template, plus a handle template (`outline.py`, `analyse.py`)

Outlines cut through the axis every 5°, from the underside of the foot round the outside to the top of the rim
(foot, body, shoulder, neck, lip). The scan file is in inches and the rim was at the bottom; both are corrected.

## Results (analyse_Vase.txt)
1. **Every outline around the jar is the same curve.** Fitting each outline to a common one with a small shift
   and tilt, the shape left over is, rms: rim 13 µm, neck 14, body 15 (90% of outlines within 17-21), at the
   scanner floor. The foot differs more (60 µm). The tilt needed follows a once-per-turn pattern (96%), which is
   the signature of our axis being slightly off, not of the jar.
   → **One template, swept round, makes the whole outline: lip, neck, shoulder, body and foot.**
2. **Tightest inside corners:** under the lip (z ≈ -7 mm, radius 0.32 mm) and at the foot (radius 0.88 mm).
3. **A tracer with a round tool tip:** tip radius 0.5-1 mm leaves at most 50 µm in those corners; 2 mm leaves
   250 µm, 3 mm leaves 0.6 mm. So the tool tip needs a radius of about 1 mm or less, or those two corners were
   cut or finished separately.
4. **Through the handles:** the handle stands out between 30 and 48 mm below the rim (up to 9.3 mm). Outside that
   band the outline through the handle matches the body outline to 20-26 µm (foot 259 µm).
   → **A handle template = the body template plus the handle shape.** Switching to it at the handle stops
   (5-25° and 180-205°) adds the handles without disturbing the rest of the outline.

## What machine this points to
A **2D tracer at each turntable stop**: a stylus is run round a cut-out template plate of the full outline, and a
rigid parallel linkage (or a 1:1 pantograph) makes the tool trace the same path on the jar. The turntable is then
turned to the next index hole. At the handle stops a cam on the turntable rim slides the handle plate into place.
No curve needs a mathematical formula: the template carries the whole shape, however it was first drawn.

## Without a template: the whole outline from settings (`settings_fit.py`, `settings_fit_Vase.txt`)
The whole outline (foot to rim top, 136 mm long) split into K circular arcs, each with its best radius and pivot:

| arcs | settings (radius + pivot r, z per arc) | rms (µm) | rim / neck / body / foot | joints: median kink |
|---|---|---|---|---|
| 6 | 18 | 87 | 108 / 78 / 76 / 133 | 17° |
| 8 | 24 | 42 | 63 / 43 / 15 / 99 | 16° |
| 10 | 30 | 23 | 33 / 38 / 13 / 26 | 6° |
| **12** | **36** | **12** | 21 / 8 / 7 / 26 | **1.7°** |
| 14 | 42 | 8 | 9 / 8 / 7 / 11 | 2.6° |

- **12 arcs reproduce the whole outline at scanner level (12 µm).** The joints are nearly smooth (median kink 1.7°),
  so neighbouring arcs almost share tangents, as linked bars would make them.
- The 12 settings fall into three groups: the body and shoulder (5 long bars, radius 64-138 mm, pivots beyond the
  axis), the neck (one concave bar, radius 85 mm, pivot outside the jar), and the lip and foot (small radii of
  1.4-11 mm, about the size of a shaped tool tip or a small swing arm).
- Only 5% of the outline is straight (radius > 500 mm). So it was not left as flat facets: a rough cut in
  straight facets, then sanded, would need facets short enough to disappear into the curves. The data can't tell
  "facets sanded into curves" from "set curves" (see `../analog/findings_mechanisms.md`: arcs, spirals and blended
  hand-overs fit equally), but the near-tangent joins fit a linked-bar machine well.
- Machine: a peg board (pivot positions), a set of bars (radii), and stops for the hand-overs, on the same turntable
  and index plate. A design is a list of about 36 numbers. Tolerances from `../machines/settable.txt`: independent
  bars need settings to about 15-20 µm; linked bars tolerate 100-200 µm.

## Handle bars (`handle_bars.py`, `handle_bars_Vase.txt`)
The outline through a handle leaves the body outline between 25 and 55 mm below the rim. It is matched to 14 µm
by 7 arcs: five short ones (radius 1.9-18 mm) for the handle's rounded faces and two long ones (85 and 134 mm)
that blend it into the body. At a handle stop these 7 bars replace the body bars across that height. Animated in
`twelve_bars.html` (passes alternate between a body stop and a handle stop).
