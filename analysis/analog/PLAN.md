# Plan: precision without computation (Dec 2026)

**Question.** Could a non-programmable machine (levers, cams, templates, gears, worn-in bearings, lapping)
make the most precise vases (the "UnchartedX" set), however precise they are?
We need no claim about who made them or when: the paper shows feasibility, not history.

**Origin.** The user's disagreement with Mark Qvist (about 2023), whose analysis found geometric design in the
vases and expressed doubt that even modern CNC could replicate them. The user's counter-point: analogue
computers (Kelvin tide predictor, Michelson harmonic analyser) compute curves with no digital machine, and
precision comes from mechanics, not from computation.

## 1. The target: what any method must reach (from our measurements)

| feature | measured (UnchartedX set) | source |
|---|---|---|
| out-of-round (oval, 2 per turn) | 11-38 um, median 14; at the scanner floor | paper 1, modref/compare.txt |
| higher lobes (3+ per turn) | at or below scanner level | machine/lobes*.txt |
| profile: smooth, no flank dips | V-signs 0 of 4 | paper 2 / paper 3 |
| bore on the same axis as the outside | (fill in from bores / wall maps) | machine/findings_bores.md |
| Vase-1 ribs | rib and rim axis tilted ~0.45 deg to the body: separate set-up | vase1/README.md |
| design ratios | no pi / phi / simple-fraction rule beats chance (our test, 42 jars) | ratios/findings_ratios.md |
| scanner floor | ~6-15 um (machined references) | paper 1 section 3.7 |

Note: our ratio test does not support a fixed geometric design. That does not rule out a tunable machine
(section 3); it means the "settings" would not be special numbers like pi or phi.

## 2. Ways it could be done (all non-programmable)

| feature | candidate methods | precision comes from |
|---|---|---|
| roundness | spindle in worn-in bushings; lapping against a rotating lap; between-centres turning | averaging: errors wear out |
| smooth profile | template + follower (copy turning, as in Blanchard's 1818 lathe); swing-arm or radius bar; string-and-pin curves; profile scraper | the template, itself made by lapping or scraping |
| profile as a sum of curves | harmonic-synthesiser linkage (Kelvin, Michelson): pulleys and cranks add sine terms | gear ratios, crank lengths |
| bore on axis | drilling on the same spindle without re-chucking; tube drill with abrasive | sharing one axis |
| ribs, decoration | rose-engine cams (ornamental turning, 1500s on); index plate | cam shape, index steps |
| handles | second set-up with an index (our Petrie evidence suggests vertical passes) | indexing |
| surface finish | lapping and polishing with graded abrasive; tumbling | abrasive size |

Key references to obtain: W. R. Moore, *Foundations of Mechanical Accuracy* (1970);
C. J. Evans, *Precision Engineering: An Evolutionary View* (1989); Whitworth three-plate method;
Thomson (Kelvin) tide predictor (1872); Michelson & Stratton harmonic analyser (1898);
Holtzapffel, *Turning and Mechanical Manipulation* (ornamental turning).

## 3. The tunable-machine hypothesis (the user's idea)

One machine with a few related settings (swap a template, move a pivot, change a gear or crank) makes a family
of designs. That would explain why no two vases match.

**Testable predictions:**
1. **Few parameters.** Each profile fits a mechanism model with 3-6 parameters (e.g. a sum of a few sine terms,
   chains of circular arcs, or conic sections) to near the scanner floor, where a generic spline needs many more.
2. **Shared form.** All vases fit the *same* model; only the settings change.
3. **Stepped settings.** If settings come from gear teeth, holes or notches, the fitted values sit on steps
   (e.g. crank lengths in whole units, ratios of small whole numbers) rather than spreading smoothly.
4. **Linked settings.** Settings change together (one adjustment moves several features), visible as
   correlations between fitted parameters across vases.
5. **Contrast.** Handmade and Petrie vessels should fit these models worse, or with scattered settings.

**Data limits.** Only 3-5 usable UnchartedX vases. Add Maximus Energy (8) and the best Petrie and modern
machined vessels as a range. With so few, predictions 3 and 4 can only be weak. More scans would help most here.

## 4. Work plan

1. **Spec table.** Fill in section 1 completely from our results (bore offsets, profile residuals).
2. **Profile models.** Fit candidate mechanism models to each profile: (a) sum of sines, harmonic-synthesiser
   style; (b) chains of circular arcs (radius bar / compass); (c) conics (string and pins). Compare against
   splines using a penalised fit (AIC/BIC), with residuals measured against the scanner floor.
3. **Tunable test.** Predictions 2-5 on the fitted parameters, with shuffled and synthetic controls.
4. **Error budget simulations.** Simulate each mechanism with realistic flaws (bearing play, wear, template
   error, abrasive size, lapping time). Show which ones reach the section 1 numbers, and how fast. Include
   a simple lapping model to show roundness improving with time without any reference.
5. **Optional demonstration.** A small rig: lap a plaster or soft-stone part round, or copy a template with
   a follower, then scan it. A measured result would be the strongest evidence.
6. **Write-up.** Paper 4: "Precision without computation". Preprint first, as before.

## 5. Prior work (first search, Dec 2026)

- **Qvist 2023** (unsigned.io): geometric analysis of one vase; doubts CNC could replicate it. Argues design,
  not mechanism.
- **Fomitchev-Zamilov 2025** (npj Heritage Science / Maximus Energy): metrology; reads lathe marks and
  "advanced technique".
- **Vdovina / "Scientists Against Myths"**: hand-made replicas with sand or emery and a copper tube, high
  precision reached by hand (time: years per vessel).
- **Precision-engineering history** (Moore, Evans, Whitworth): accuracy bootstraps without references;
  not applied to these vases as far as found.
- **Not found:** any study that sets a measured precision spec for these vases and shows a specific
  non-programmable mechanism can reach it, or that tests a "tunable machine" family. This looks open.
  Needs a deeper search before writing (Google Scholar, ornamental-turning literature, analogue-computer
  history).

### Prior work, second search (19 Dec 2026)
- **Stocks** (Antiquity 1993; *Experiments in Egyptian Archaeology*, 2003, 2nd ed. 2022): 250+ reconstructed tools.
  A bow fails to turn vessel borers (inertia, sand friction). Vessels were shaped before boring. Copper tube + sand
  for coring. Hand-level tools, no mechanism aimed at micrometre precision.
- **The Egyptian "crank" drill** (forked shaft, two stone weights; Old Kingdom reliefs): debated whether it is a
  true crank (Hartenberg & Schmidt, *Technology and Culture*). A real ancient rotary mechanism we can model.
- **Petrie** argued Old Kingdom diorite bowls were truly turned (one bowl knocked off centre and re-centred).
- **Fomitchev-Zamilov 2025**: outsides turned against a grinding block, perhaps with a hand crank; insides by
  boring bars or grinding heads. Closest existing mechanism claim, with no error budget.
- **2026 claim** (interviews/blog): the most precise private vases are consistent with modern manufacture; the
  author crowdfunded lathe-turned replicas. Check source; relevant to the "who" question, not to ours.
- **Harmonic synthesisers** (Kelvin; Michelson, up to 64-80 terms; pin-and-slot cranks): well documented, but
  nobody has linked them to shaping vessels. Our first fits show a cosine series fits vase profiles badly, while
  chains of arcs fit well, which points toward radius-bar or template methods rather than a harmonic synthesiser.
- **Qvist "Abstractions Set in Stone"**: not found by search. Get it from unsigned.io directly.
- Still open: no study sets a measured spec and shows a named non-programmable mechanism reaching it.

## Keep: the machine ladder (user, 20 Dec 2026; updated 21 Dec 2026)
Two ladders from `docs/machines/DESIGNS.md` form the centrepiece tables of paper 4 and a video segment. Keep the numbers in step with `machines.txt` and the findings files.

**Ladder 1: roundness (pivot, stops, lap).** Simulated on PV001 and Petrie UC5408A.

| | M1 | M2 | M3 | M4 | M5 |
|---|---|---|---|---|---|
| Pivot | wooden peg | worn-in stone pivot | same | same | better worn-in pivot |
| Stops per turn | 36 | 120 | 360-hole plate | 360 | 360 |
| Tool guide | hand template | template on a guide | guided slide | guided slide | slide + 1:5 pantograph |
| Finishing | none | none | none | rotary lap, 20 µm grit | lap, 5 µm grit |
| Oval / out-of-round / profile (µm) | 392 / 930 / 61 | 149 / 378 / 29 | 33 / 129 / 15 | **26 / 37 / 15** | 8-24 / 20-31 / 4 |
| Matches | rough Petrie | **Petrie** | between | **UnchartedX** | beyond scanner limits |

**Ladder 2: how the outline is stored.** Any of these can sit on the M4 base and be followed by the lap. Ordered low to high: no consumables ranks higher, then less work for about the same error, then less thought (tie-break).

| | P0 template | P2 4:1 pantograph | P3 wrapping band | P5 batten + blocks | P1 radius bars | P3b rolling bar | **P6b arc knobs (fixed pivots)** | P4 peg board (discs) |
|---|---|---|---|---|---|---|---|---|
| Shape stored as | full-size template | 4× template | row of pegs, band wraps onto them | pegs on a 4× drawing + 2-5 corner blocks | 12 + 7 bar settings | pegs + seats on one stiff bar | 8-10 arms: pivot across, up, arm length (24-30 knobs) | 34 peg runs |
| Consumables | template per design | 4× template per design | copper band (wears, kinks) | thin metal strip (fatigues) | none | none | none | none |
| Setting up needs | carving | carving (4× easier to carve accurately) | fitting | **nothing: pegs on the drawing** | compass on drawing | fitting | knobs set to numbers (design choices or compass off a drawing) | fitting (computer) |
| Work while cutting | none | none | 9 re-hooks | none | 19 resets | none | none (hand-over at height stops) | none |
| Outline fit | template | template ÷ 4 | 8 µm (PV001) | **20-40 µm, all 5 UnchartedX** | 12 µm (PV001) | 8 µm (PV001) | 24-68 µm ideal; 41-77 µm with 0.1 mm board errors (4 vases) | 12-24 µm (4 vases; PV001 lip fails) |
| Weak point | bar wobble | pin play | radius can only shrink per hook-up | joins (finishing smooths) | hand settings | bar must pass back through used pegs; unproven | many tight arcs at neck/lip | hard to programme |

**P3 wrapping band, in short.** A copper band is fixed at one end with the tool on the other, and swung while held tight. It wraps onto a row of pegs; each new peg shortens the swing radius, so the outline becomes a chain of arcs, each starting tangent to the last (smooth joins, no settings changed mid-pass). Fit: 18 arcs, 8 µm on PV001. Catch: wrapping only shrinks the radius, but the outline's radii go up and down (130, 94, 65, 79, 58 … mm), so the band must be unhooked and re-hooked about 9 times. P3b (rolling bar) tried to remove the re-hooks; its bar would have to pass back through pegs it has already used. Details: docs/machines/p3/FINDINGS.md.

**Pantograph (P2) needs:** a 4× template per design (the only consumable, but easier to make accurately because errors shrink 4×), four bars with five pin joints (reusable), a fixed pivot and a counterweight. Its accuracy is limited by play in the pins near the tool.

Drawings: `docs/machines/designs/` (P0, P1, P2, P4, P5, M2, M4). Animations: radius bars, P3, peg board, over-the-top discs, batten (`docs/machines/batten/batten_machine.html`).
**Handles are left out of the machine claim**: they were worked by hand afterwards (dips, rounded edges, uneven sides).
**Also tried (table for the paper):**

| Method | Idea | Result | Why rejected | Files |
|---|---|---|---|---|
| Sum of sine waves | outline as a few harmonics (harmonic-analyser style) | fits badly | outline is arcs, not waves | docs/analog/ |
| Conics, rolling curves, blends | other simple curve families | worse than arcs | arcs fit best | docs/analog/ |
| Stepped pivot settings | radius bars set on a fixed scale of steps | no steps found | radii are continuous | docs/analog/pivot_steps.py |
| Four-bar linkage | coupler curve traces the outline | 1 linkage 0.5-1.3 mm; 3 linkages 90-170 µm rms | wrong curve family | docs/machines/linkage/ |
| Standard-curve kit | few shared French-curve pieces | 4-8 pieces cost 3-10× the free fit; no shared set | no sign of a kit | docs/machines/kit/ |
| Lever-ratio discs | tilted slides, sloped fulcrum: 12 discs, 14 µm | worked | an over-elaborate template | docs/machines/cams/lever_discs.py |
| Two-pass (radius as board for the lip) | separate pass for PV001's sideways lip | lip 6-10 µm | extra machine for one feature | docs/machines/cams/swap_lip.py |
| Easy-rule disc settings | disc = change in radius between marks, no fitting | Vase-5 64 discs for 37 µm | 5-10× the discs | docs/machines/cams/easy_program.py |
| Standard unit for disc sizes | throws as whole multiples of a unit | no unit found | ≤1 mm works but shows nothing | docs/machines/cams/unit_size.py |
| Batten alone (no blocks) | strip through pegs only | body fine; tight bends need a 6-15 µm strip | too thin to make | docs/machines/batten/ |


## 6. Programmable machines: results so far (20 Dec 2026)
Details: docs/machines/DESIGNS.md, docs/machines/cams/FINDINGS.md, docs/machines/batten/batten_fit.txt.

**Cam summing (round discs turned half a turn by peg runs, pushes summed):**
- Peg board P4, master = distance along the outline, separate radius and height stacks. PV001 whole outline with 24 discs: 19 µm rms. Handles: 10 more discs, 14 µm.
- Tolerances: peg start ±0.05 mm, detent ±2°, disc offset ±10 µm → ~24 µm. Linen cord is too stretchy (~0.4 mm); bronze wire or rigid stacked slides work.
- Fewer discs: tilted slides plus a sloped-fulcrum lever reach 12 discs / 14 µm. The user judged this an over-elaborate template; dropped.
- Over-the-top discs, height = board (single pass, the user's preferred layout). 12 discs: Vase-5 12 µm, Vase-3 17, Vase-2 24 µm. Vase-1 needs 16 discs (38 µm). PV001 fails at its sideways lip (~0.5 mm). Vase-5 handles: 8 more discs, 24 µm.
- Two-pass (radius as the board for the lip) fixes PV001's lip (6–10 µm) but was dropped by the user.
- Programming: the fitted settings need a computer (or long trial and error). A no-maths rule (disc = change in radius between evenly spaced marks) needs 5–10× the discs: Vase-5 64 discs for 37 µm. Judged unintuitive.

**Batten (bendy strip on pegs) = adjustable template.** Pegs go on points read straight off a full-size drawing, a few more where it bends; no calculation. Ideal-spline test (rms / max µm):

| pegs | PV001 | Vase-1 | Vase-2 | Vase-3 | Vase-5 |
|---|---|---|---|---|---|
| 20 | 80 / 318 | 483 / 967 | 46 / 211 | 84 / 372 | 75 / 397 |
| 30 | 18 / 87 | 126 / 507 | 32 / 150 | 28 / 115 | 38 / 206 |
| 40 | **8 / 41** | 54 / 211 | **19 / 136** | **19 / 109** | **25 / 113** |

It handles PV001's lip too, because the strip follows the outline itself, not the height. Caveats: a real strip is only spline-like for gentle bends, and the tool still has to follow the strip (tracer or pantograph). Not yet tested: stiffness, peg error, a strip on a 4:1 pantograph.

**So far, the most intuitive programmable options:** P1 radius bars (compass arcs drawn on the full-size drawing, the way architects set out mouldings; 19 settings, 12 µm) and the batten (30–40 pegs on the drawing). Cam machines fit with few discs but are hard to set.

### Batten physics (batten_physics.py, 20 Dec 2026)
- **A real strip matches the ideal curve.** The strip sliding through its pegs (an elastica) fits as well as the ideal spline: 40 pegs give PV001 9 µm, Vase-2 19, Vase-3 19, Vase-5 26, Vase-1 57 µm rms.
- **Peg error (40 pegs, full size):** sd 20 µm → 22–32 µm rms; 50 µm → 54–59; 100 µm → 93–100. On a 4:1 pantograph the tool error is a quarter, so 0.1 mm peg placement gives ~25 µm at the tool.
- **The deal-breaker is bend tightness.** The tightest radius on each outline is 0.5–0.95 mm, at the lip or neck. An elastic strip that tight must be under 6 µm (bronze) or 15 µm (wood) thick; 12–61 µm even at 4:1. That is foil, which won't hold a curve between pegs.
- So the batten can set out the body (long gentle curves), not the lip and neck corners. Those need a fixed template piece or hand finishing.

### Batten + corner blocks (batten_blocks.py, 21 Dec 2026)
- A thin strip sprung through pegs on a 4:1 drawing does the body. Small carved corner blocks (single arcs) take the bends too tight for the strip, at the neck, lip and foot. A pantograph cuts the jar at 1/4 size.
- With a strip that bends to a 5 mm radius (about 0.3 mm wood or 0.12 mm bronze at 4:1), 2–5 blocks give 20–40 µm rms on all five UnchartedX outlines (PV001 20, Vase-1 40, Vase-2 22, Vase-3 27, Vase-5 30). That matches the 12–16 disc machine with no fitting: setting up means placing pegs on a drawing.
- Stiffer strips need many blocks (body radii are only 20–60 mm). The worst points (120–190 µm) are at strip/block joins, which finishing would smooth.
- **Best "programmable" candidate so far** for the body outline. Animation: docs/machines/batten/batten_machine.html (Vase-5).
- **Handles: not made this way.** A second peg lane can reproduce the Vase-5 lug (36 µm rms, 7 blocks), but our earlier evidence says the handles were finished separately (handle dips, rounded edges, uneven sides). The paper should present the batten as a **body-outline** method only, with the handles as later handwork. The handle lane in the animation is a demonstration, not a claim.

### Other options tested and rejected (21 Dec 2026)
- **Standard-curve kit** (French curves, kit/): 4–8 shared pieces cost 3–10× the free-fit error. There is no sign of a shared set of curves across vases (weak negative; the search is noisy).
- **Four-bar linkage** (linkage/): even three linkages only reach 90–170 µm rms. Coupler curves are the wrong shape family.
- **Standard unit for disc sizes** (cams/unit_size.py): no unit found. Whole-unit discs still work if the unit is about 1 mm or less.

## 7. Setting the machines without a computer (user, 21 Dec 2026)
Machines whose settings we fitted by computer (cam discs, wrapping band, rolling bar) need an ancient way to find them. User's idea: as with tides, one machine *analyses* (Kelvin's harmonic analyser decomposed tide records), another *synthesises* (the tide predictor). Options to work out: a tracing analyser that turns a master drawing into disc settings; local differences read with dividers (no maths, 5–10× discs); trial cut + feeler + adjust (physical least squares); disc-and-wheel integrators and planimeters. Draft text in paper 4 section 6.
Framing fix: the claim is **no Turing (digital, programmable) machine**, not "no computation". Pantographs multiply, discs add, the batten solves a spline; all allowed.

## 8. Feature-knob test (21 Dec 2026, docs/machines/knobs/FINDINGS.md)
- **Machine idea (user):** abstract inputs, with no drawing needed. Each arc has a radius knob and a length knob.
- **Main result:** with one machine "easing" length (2–5 mm), 8–10 arcs (17–21 knobs) fit PV001, Vase-2, -3 and -5 to 19–57 µm. Sharp joins are 3–10× worse, and a batten with a similar number of knobs is worse too.
- **Corrected:** the easing gain was mostly a fitting artefact. A well-started sharp-join chain is only about 10% worse. So 8–10 arcs (16–21 knobs) do the job, with or without easing. Whether the small arcs are joins is not established.
- **Straight sections** are a knob at a very large radius (Vase-2, 512 mm).
- **Vase-1** needs a separate rib set-up.
- **Next:** design an arc-knob machine (a radius arm with settable length, stepped by a length counter, with a finite-size follower giving the easing). Test whether the easing comes out naturally from that machine.

## 9. P6b fixed-pivot arc-knob machine (21 Dec 2026, docs/machines/arcknob/)
- **Design:** one arm per arc, each with a settable pivot (r, z) and length. That makes 3 knobs per arc: 30 for PV001, 24 for the others. A hand-over lever passes the tool from one arm to the next.
- **Results:** with board errors of 0.1 mm, the jar error is 41–77 µm rms (PV001 77, Vase-2 60, Vase-3 68, Vase-5 41); with 0.2 mm, 70–97 µm. Errors stay local.
- **Compared with the trolley,** which reached 170–1300 µm, this is far better.
- The fit chose almost no hand-over easing, so the lever is not needed.

## 10. Loss chain on all automatic and settable machines (machines/loss_chain_all.py)
The same losses were applied to each machine: backlash, frame give, tool wear, stick-slip, heat, plus the effects special to each design. Mixes are as for the discs: realistic = 20/20/50/5/10, rough = 50/50/200/10/20.

| Machine | Realistic: left µm / bump mm | Rough: left / bump | Special term |
|---|---|---|---|
| P4 discs | 12.6 / 0.028 | 51 / 0.101 | none |
| P5 batten + 4:1 pantograph | 11.7 / 0.025 | 48 / 0.094 | strip creep 0-100 µm: no harm (it partly offsets wear) |
| P6b arc knobs | 12.6-19.8 / 0.028-0.029 | 52 / 0.101 | arm hand-over error 0-50 µm per run: local, adds up to 7 µm |

- All three machines come out almost the same. The cutter, not the way the shape is stored, sets the limit: tool wear first, then stick-slip.
- The pantograph's 4:1 reduction gives the batten a small edge, because it divides play and jitter by four.
- Arc-knob hand-overs stay local, so they barely change roundness. They would show as small kinks at the joins, but the scans' curvature shows no steps (paper 4, section 5.7). That points to hand-overs better than about 10 µm, or to polishing afterwards.
