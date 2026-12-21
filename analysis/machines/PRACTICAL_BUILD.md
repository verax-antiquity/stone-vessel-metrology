# A practical build of the radius-bar machine (concept, 20 Dec 2026)

Goal: draw PV001's whole outline with 12 body bars + 7 handle bars, at every turntable stop, using only
materials and skills plausible for early dynastic Egypt (or earlier, by assumption).

## Key practical trick: one bar at a time, all the way round
Don't change bars at every stop. Set bar 1, cut its arc at every stop round the jar, then set bar 2, and so on.
A whole jar needs only **12 body settings + 7 handle settings**, not 12 × 360.

## Parts
1. **Base and turntable:** a heavy stone base with a hard stone pivot in a socket (door-pivot style), a wooden or
   stone turntable, and an **index disc** with 72 holes (5°) plus a second row offset for finer stops, and a peg.
   The jar blank is bedded on the turntable in gypsum or resin.
2. **Peg board:** an upright stone or hardwood slab beside the jar, standing in the plane through the axis,
   drilled with a grid of holes for the pivot pegs. Pivot positions are set by measuring from two datum lines
   (the axis line and the rim line) scribed on the board.
3. **Swing arm:** one arm per setting, or one arm with a slot and clamp to set its length. Only the distance from
   pivot to tool tip matters, so the arm can be **C-shaped**: it loops over the rim and round the jar, which lets
   the pivot sit on the far side of the axis (the body bars pivot up to 95 mm beyond it).
4. **Stop pins:** two pins in the board limit each arm's swing, so it stops at the hand-over points. For tangent
   (smooth) hand-overs, the next pivot is set on the straight line through the last pivot and the hand-over point,
   sighted with a straightedge on the board. This is the "linked bars" rule that makes settings forgiving
   (100-200 µm).
5. **Tool at the arm's tip:** a copper or stone scraper fed with quartz sand. Or, for vertical milling, a small
   bow- or cord-driven spinning bit with sand. The tool's own tip shape cuts the tiny lip and foot curves
   (radius 1.4-3 mm), so those need a shaped tip rather than a separate arm.
6. **Handle cams:** at the handle stops, pins in the turntable rim mark where the handle bars are used. Body arms
   6 and 7 stop short (extra stop pins) across the handle height; arms H1-H7 cut the handle shape. The handle's
   side faces form where the switching starts and ends. The holes are bow-drilled afterwards.
7. **Feed:** rough the blank by eye first. Then bring each pivot in by small steps with thin copper shims or
   wedges until the arm just stops cutting. Last, take a few spark-out passes at the final setting.
8. **Finish:** rotary lap with fine sand (sets the final roundness; see lap_sim), then hand polish.

## Errors that matter, and the cure
- Pivot play in the board: tight pegs in worn-in holes.
- Arm flex: short and thick where possible; C-arms in stone or hardwood, and light cuts.
- Settings: the linked-bar rule (above) makes them 10× more forgiving.
- Roundness: the turntable pivot and the lap, not the arms.

## Alternative: design with bars, produce with a template
Use the bar machine once to cut a **master template** plate, then make every jar with the simpler tracer
(`../wholeprofile/whole_profile_machine.html`). Settings give a new design; the template copies it quickly.
