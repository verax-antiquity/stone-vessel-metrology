# A ladder of simple machines that can make the vessels (simulated in 3D)

Code: `machines.py` (results `machines.txt`), handle switching `../analog3d/handle_sim.py`, lapping `../analog/lap_sim.py`,
error budgets `../analog/machine_error_sims.py`. Each machine is simulated on a real vessel's smoothed profile
(PV001 "Vase" and Petrie UC5408A) and measured the way we measure the scans.

**Common idea (the user's hypothesis):** the blank stands on a vertical pivot. It is worked vertically: a tool
on a guide that follows a profile template is run up and down, then the blank is turned to the next stop. No
lathe drive, no gears, no programme. The handles are left standing by switching the guide at the stops where the
tool would hit them.

| | M1 | M2 | M3 | M4 | M5 |
|---|---|---|---|---|---|
| Pivot | wooden peg | stone pivot in worn-in socket | same | same | better worn-in pivot |
| Stops per turn | 36 marks | 120 marks | 360-hole index plate | 360 | 360 |
| Tool guide | hand-held template | template on a guide | guided slide | guided slide | slide + 1:5 pantograph |
| Finishing | none | none | none | rotary lap, 20 µm grit | lap, 5 µm grit |
| **Oval (µm)** | 392 | 149 | 33 | **26** | 8-24 |
| **Out-of-round (µm)** | 930 | 378 | 129 | **37** | 20-31 |
| **Profile error (µm)** | 61 | 29 | 15 | **15** | 4 |
| Fits | rough Petrie | **Petrie (oval 70-900, oor 90-530)** | between | **UnchartedX (oval 11-38, oor 10-40, profile ~16-20)** | better than scanners can check |

## Second ladder: how the shape is stored (drawings in `designs/`, P3 in `p3/`)
The first ladder (M1-M5) is about **roundness**: pivot, stops, lap. This one is about **the outline**: how the
machine "knows" the curve, from a fixed template to a curve that changes on its own. Any of these can sit on the
M4 base (worn-in pivot, 360 holes) and be followed by the lap, so roundness comes from the first ladder.
Columns run low to high: no expendables ranks higher, then less work for about the same error, then less thought (tie-break). Corner blocks count as reusable; the batten's thin metal strip and P3's copper band are consumables, as are the templates of P0/P2. So P5 is top of the consumable machines and below P1, P3b and P4, which use none.


| | P0 template tracer | P2 4:1 pantograph | P3 wrapping band | **P5 batten + blocks** | P1 radius bars | **P3b rolling bar** | **P6b arc knobs (fixed pivots)** | **P4 peg board (cams)** |
|---|---|---|---|---|---|---|---|---|
| Shape stored as | full-size template | 4× template | row of pegs | pegs on a 4× drawing + 2-5 carved corner blocks | 12 + 7 bar settings | pegs + seats on one bar | 8-10 arms: pivot across, up, arm length (24-30 knobs) | 34 clamped peg runs (12 R, 12 Z, 10 H) |
| Change shape by | new template | new template | moving pegs | moving pegs, swapping blocks | resetting bars | moving pegs and seats | turning knobs | moving pegs |
| Curve switching | follows template | follows template | automatic, but re-hooked 9 times | none needed: one strip, runs onto blocks | by hand, 19 times | **fully automatic** | automatic, height stops | **fully automatic**, handles by a lever at handle stops |
| Joins | as template | as template | perfectly smooth | smooth slope; curvature jumps at strip/block joins | small gaps (51 µm) and kinks (1.7°) | perfectly smooth | slopes match; small kinks if knobs are off | smooth (half-turn cams) |
| Outline fit to PV001 | template accuracy | template ÷ 4 | 8 µm (18 arcs) | 20 µm (4 blocks); all 5 UnchartedX 20-40 µm, no fitting | 12 µm | 8 µm (18 arcs) | 68 µm (77 with 0.1 mm errors) | radius 19, height 18, handle 14 µm |
| Extra parts | stylus, weight | 4 bars, 4 pins, counterweight | copper band, 2 peg rows | thin strip (~0.3 mm wood at 4:1), pegs, blocks, 4:1 pantograph | pegboard, swing arm, stop pins | stiff bar with 18 seats (8 one-way latches), pegs at 2 depths | cross-slides with scales, arms, height rod, pantograph | 34 eccentric discs, cage gears, stacked slides, crank |
| Weak points | long sliding bar wobbles | pin play near the tool | re-hooking | strip must be thin; worst points at joins (120-190 µm, finishing smooths); handles done by hand | 19 manual settings | the bar must pass back through pegs it has used; latches meant to allow it, unproven | many tight arcs at neck/lip; 24-30 knobs | peg starts to 0.05 mm (set by test cut + shim); long runs need big gears |

## What each step adds, and why it matters
- **More stops** shrink the facets: 150 stops leave 11 µm facets on a 50 mm radius; 360 leave 2 µm.
  An index plate of 360 holes can be laid out with dividers alone (hexagon, then bisect and step off).
  Setting each stop to 0.1-0.3° is enough; index error barely matters.
- **A worn-in stone pivot** cuts the play and the 2-per-turn wobble. It's made more accurate by being used:
  the pivot and socket lap each other.
- **A guided slide** stops the tool's reach varying from stop to stop. This is the biggest single gain,
  because reach error spreads into many small bumps all round.
- **The rotary lap** is what takes it to UnchartedX level. A long lap fed slowly, with fine grit, removes the
  bumps and facets (out-of-round 129 → 37 µm). Its limit is the grit size, not the machine's precision.
- **The oval that is left is the pivot's own wobble, copied into the work.** That's why even the best vessels keep
  a small clean oval: in the simulation the final oval equals the pivot's 2-per-turn wobble (30 µm in → 26 µm out;
  10 µm in → 8 µm out). This explains the UnchartedX ovals (median 14 µm) without needing anything else.
- **The pantograph** (a template drawn large and copied at 1:5) takes the profile to 4 µm, below what the scans
  can measure. It isn't needed to match the data; M4 already does.

## M4b: the settable machine (radius bars instead of a template) — `settable.py`, `settable.txt`
Same pivot, index plate, slide and lap as M4. The profile is drawn by 4-6 radius bars, one per arc; stops on the
slide hand over from one bar to the next. A design is a list of about 12 settings (per arc: bar length, pivot peg
position, hand-over height). Change the settings, get a new jar: the user's tunable machine.

Two ways to build it, very different tolerance:

| | profile error from settings (µm), setting error 20 / 50 / 100 / 200 µm |
|---|---|
| **Independent bars** (each pivot peg set on its own) | Vase 18 / 38 / 75 / 148 — UC5408A 29 / 73 / 148 / 295 |
| **Linked bars** (each new pivot slides along the previous bar, so arcs always join smoothly) | Vase 1.5 / 3.7 / 7.4 / 15 — UC5408A 1.5 / 3.7 / 7.4 / 15 — Vase-5 0.6 / 1.5 / 2.9 / 5.9 |

- Independent bars need every peg set to about 15-20 µm to reach UnchartedX profiles. That's hard by hand.
- **Linked bars tolerate 100-200 µm setting error**: 10 times more forgiving. Linking the bars removes the steps
  at the joints, so a setting error only bends the curve slightly. This is buildable with ancient means.
- On top of the setting error comes how well 5 arcs match the shape (Vase 12 µm, UC5408A 3, Vase-5 13).
  Together, about 13-20 µm: the UnchartedX profile level.
- Oval and out-of-round are the same as M4 (26 and 37 µm): set by the pivot and the lap, not by the bars.
- Is this "programmable"? Only as settings changed by hand, like the dials of a harmonic analyser. No stored
  sequence, no logic.

## Handles (from the 3D handle simulation)
- At the stops where the tool would hit a handle, the guide is switched: a cam on the turntable rim, or a second
  template, holds the tool off over the handle's height.
- **If both modes share the body template, the switch leaves no trace** (UnchartedX dip 4 µm).
- **A slightly flatter handle-mode template, worked with a broad tool, reproduces the Petrie handle dips**
  (cut in ±42°, base to handle, about 185 µm, oval across the handles, all 8 "across" jars). The dips may
  equally be a finishing effect, as the user suggests; either way, they don't affect the main shape.

## Petrie jars
M2 matches their oval and out-of-round. Their profiles are fairer than M2 gives (3-47 µm vs 29), which fits hand
finishing afterwards that smooths the profile but not the roundness. Sand finishing would also round the edges
(see `../analog/tumble_budget.txt`).

## Ancient feasibility (materials and skills of the 4th-3rd millennium BC)
- Needs: a heavy wooden or stone frame; a hard stone pivot and socket (the Egyptian door-pivot socket is the same
  part); a rim disc with holes or notches and a peg; a wooden or copper template; a sliding carriage in a wooden
  or stone guide; copper or stone tools with sand abrasive; a lap (a curved stone or wooden block with abrasive).
- **No gears, no screw threads, no fine graduations, no programme.** Precision comes from three old tricks:
  parts that wear each other in, many stops, and lapping, which averages out errors.
- Against the Antikythera mechanism (about 30 hand-cut bronze gears, a pin-and-slot linkage, finely divided
  scales): M4 is simpler. Its hardest single part is the 360-hole index plate, a simpler version of the
  Antikythera's divided scales.

## Limits
- 2-D-per-height model: the tool face is flat, the lap is rigid, material removal is idealised, and cutting
  forces and stone chipping aren't modelled.
- Error sizes per machine are assumptions, chosen to be plausible, not measured on any real reconstruction.
  The useful result is the *scaling*: which error each step controls, and which part sets the final oval.
- This shows a simple machine *could* make them, not that one *did*.
