# Summing timed cam inputs (20 Dec 2026), `cam_sum_fit.py`

**Idea (user).** Several simple inputs are added or subtracted at different times to make the outline. This is
the summing principle of Kelvin's tide predictor and Michelson's harmonic synthesizer, but the inputs are timed
steps rather than endless sine waves.

**Machine model.** The carriage carries the tool down the jar. Along its track, each input is triggered in its
own height window:
- A pin or rack on the carriage turns a **round eccentric disc** (the simplest cam: an off-centre circle) through
  half a turn.
- Its follower lever rises smoothly by a set amount, or falls if it acts through a reversing lever. It then holds.
- All levers are added together by a summing bar (a whiffletree), and the sum sets the tool's radius.
- Programme = where each window starts and ends (pin positions) + each input's lift (lever ratio) + its sign.

**Fit to PV001** (normal distance, µm):

| Inputs | whole outline incl. lip | below the lip (z < −9 mm) |
|---|---|---|
| 4 | – | 115 rms |
| 6 | – | 39 |
| **8** | – | **24** (5 adding, 3 subtracting) |
| 10 | 68 | **19** |
| 14 | 55 | – |
| 18 | 54 (foot 12, body 15, neck 15, lip 41–209) | – |

- Below the lip, 8–10 round-cam inputs reach the UnchartedX range (about 20 µm).
- Far fewer inputs are needed than with sine sums. The earlier Fourier test fitted badly.
- **The lip** (top 9 mm: rolled lip and flat rim top) can't be done this way. A vertical feed maps height to
  radius, and the rim top is nearly horizontal. The lip needs its own pass or the tool-tip shape, as P0–P2
  already assume.
- **Variant tested:** a "lever-arc" input (a lever pushed by a pin, giving a quarter-circle ramp) fits much worse,
  110–240 µm. Round eccentrics are the right input shape.
- **Bar content:** every input is a lever and the summer is a set of bars. The only "cam" is a round disc.

## Timing and summing without cord (20 Dec 2026): `timing_tolerance.py`, `cam_rigid.html`
**Timing: the carriage is the master.**
- Each disc has a gear. A rack strip fixed beside the track, in that disc's own lane, covers its height window.
- Each strip is half its gear's circumference, so passing it turns the disc exactly half a turn. A detent holds
  the disc at both ends. Longer windows need bigger gears.

**Summing: stacked slides, like a compound slide.**
- Each disc's axle rides on the slide below. Its eccentric pushes a tab on the slide above: the left tab to add,
  the right tab to subtract.
- A weight keeps every layer pressed against its disc.

**Cord stretch** (2 m path, 20 N tension; what matters is the change when friction varies the tension by about
10%):

| Cord | Error |
|---|---|
| Linen cord, 2 mm | ~420 µm |
| Bronze wire, 1 mm | ~46 µm |
| Bronze wire, 1 mm, 0.5 m path | ~12 µm |

A cord version only works with short metal wire, hence the rigid version.

**Tolerances** (Monte Carlo; baseline 23.8 µm rms below the lip; full table in `timing_tolerance.txt`):

| Error source | Fine | Too much |
|---|---|---|
| Detent angle (sd) | ≤1° → 24 µm; 2° → 26 µm | 5° → 60 µm |
| Rack start position | 0.05 mm → 28 µm | 0.2 mm → 63 µm |
| Disc offset | 10 µm → 29 µm | 20 µm → 44 µm |

- The rack positions are the demanding part, because the inputs partly cancel each other (+9.4 vs −16.6 mm).
- They are static, though: they can be adjusted by shims after test cuts. The lap afterwards also helps.
- Correction to the earlier claim: the detents are forgiving only up to about 2°, not 5°.

## Subtracting inputs: start at 180° (user, 20 Dec 2026)
No rocker needed. A subtracting disc is set half a turn round at the start, so it is already giving its full lift; when its window comes it turns on and the lift falls away. Both animations now work this way. The machine's zero is set NEG = sum of |negative inputs| lower to make up for it.

## Whole profile, lip included: two-axis cam summing (two_axis_fit.py)
Master = distance travelled along the outline. Both the tool's radius and its height are cam sums.

| inputs per axis | total | rms µm | max µm | foot+body / neck / lip |
|---|---|---|---|---|
| 8 | 16 | 53 | 245 | 52 / 15 / 73 |
| **12** | **24** | **18.8** | **52** | 20 / 12 / 19 |
| 16 | 32 | 18.2 | 156 | 19 / 11 / 16 |
| 20 | 40 | 16.6 | 131 | 18 / 13 / 11 |

24 discs make the whole outline to about 19 µm. That is about the size of the Antikythera mechanism (30+ gears), and it is not out of reach.

## Programme board with removable pegs (idea)
Each lane is a slot with pegs clamped into it (or a row of holes plus a wedge to fine-adjust), instead of a fixed rack. The peg row drives a lantern pinion on the disc, and a new design only needs the pegs moved. Each start is set by trial cut and shim, to the 0.05 mm rack-start tolerance.

## Buildable height axis + peg-board animation (two_axis_ramp.py, peg_board.html)
The free two-axis fit faked the carriage's rise with a 319 mm "step" that starts before the run. I refitted the height as a steady rise geared to the master (0.82 mm per mm) plus cam corrections:
- 8 corrections: 24 µm rms, 129 µm max.
- 12 corrections: **18 µm rms, 62 µm max**; largest correction 9 mm.

Radius stays at 12 inputs (19 µm). The animation shows the board sliding past the fixed disc row. Weak point: some peg runs are long (up to ~75 mm of board) and need a big cage gear, or the board can be geared down relative to the tool.

## Handles on the peg board (handle_lanes.py)
A third group of lanes (H) is used only at the handle stops of the turntable: a marker pin flips a lever that slides the H disc row into mesh, and their sum is added to the radius. The handle outline rises steadily in height, so the height axis needs no change.

| H discs | rms µm | max µm | left over off the handle |
|---|---|---|---|
| 6 | 38 | 104 | 43 |
| 8 | 22 | 66 | 34 |
| **10** | **14** | **37** | 23 |
| 12 | 11 | 36 | 23 |

With 10 H discs the whole machine has 34 discs. The leftover off the handle (~23 µm) is where the H row should be lifted clear, so in practice it is zero.

## Fewer discs (fewer_discs.py, lever_discs.py, over_top_fit.py) — whole outline, body + lip
| version | discs | rms µm | max µm |
|---|---|---|---|
| separate R + Z stacks (current P4) | 24 | 19 | 52 |
| tilted slides (one disc pushes out and up) | 8 | 67 | 296 |
| tilted + over-the-top round trips | 5 | 61 | 381 |
| **tilted + sloped-fulcrum lever** | 10 | 19 | 143 |
| **tilted + sloped-fulcrum lever** | **12** | **14** | **71** |
| over-the-top, height = board (no Z discs) | 12 | 42 | 509 (lip) |

The lever trick halves the disc count. Tying height straight to the board fails at the lip, because the lip runs almost sideways. Animation: over_top.html. (The base, A, B and C runs with more discs were still going when this was written.)

## Lip with radius as the board (swap_lip.py) — dropped
With the radius as the board and the pegs setting height, the lip fits well: 6 discs per leg give 6–10 µm. But this needs a second pass with the machine set up the other way round. The user dropped the two-pass machine (20 Dec 2026); the result is kept for the record only.

## Over-the-top machine on other UnchartedX vases (height = board, single pass; base underside and rim top excluded)
Best of 3 attempts per fit (rms / max / lip max, µm):

| vase | height | 8 discs | 12 discs |
|---|---|---|---|
| PV001 | 120 mm | 91 / 543 / 543 | 42 / 509 / 509 |
| Vase-2 | 81 mm | 73 / 502 / 207 | **24 / 151 / 51** |
| Vase-3 | 77 mm | 23 / 97 / 65 (earlier run, 4 attempts); 45 / 449 here | **17 / 121 / 40** |
| Vase-5 | 127 mm | 62 / 410 / 410 | **12 / 55 / 12** |
| Vase-1 | 146 mm | 128 / 816 | 75 / 687 / 687; rerun, 6 attempts, **16 discs: 38 / 374 / 22** (worst point at the very foot, z 1–3 mm, i.e. the edge of the base) |

The machine works on three of the four. PV001's lip is the exception, not the rule. The fit is erratic from attempt to attempt, so these figures are upper bounds.

## Vase-5 handles on the over-the-top machine (handle_overtop.py)
H discs are dropped onto their own peg lanes at the handle stops. The handle stands out up to 7.9 mm beyond the body cut.
4 H discs: 84 / 369 µm. 6: 40 / 200 µm. **8: 24 µm rms, 68 µm max.** Whole Vase-5: 12 body + 8 handle = 20 discs. Animation: over_top_Vase-5.html.

## Can the over-the-top machine be programmed simply, without a computer fit? (easy_program.py, easy_program_adaptive.py)
Rule tested: mark the drawing at heights h apart. Each disc = the change in radius between two neighbouring marks. Every peg run spans two gaps, overlapping its neighbours by half. No fitting.

| vase | marks every 3 mm | 2 mm | 1 mm |
|---|---|---|---|
| Vase-5 | 43 discs, 79 µm | 64 discs, 37 µm | 126 discs, 16 µm |
| Vase-1 | 50, 164 | 74, 80 | 146, 30 |
| Vase-3 | 26, 268 | 39, 140 | 76, 54 |
| Vase-2 | 28, 370 | 41, 176 | 81, 74 |
| PV001 | 41, 377 | 61, 315 | 121, 327 (lip) |

Longer runs, or marks bunched where the wall bends, do worse, not better. The simple rule works, but needs 5–10× the discs of a fitted setting (12–16 discs, 12–38 µm). Trade-off: few discs need calculated (or trial-and-error) settings; simple settings need many discs. A template (P0/P2) remains the most intuitive way to "program" a shape.

## Unit-size test (standard unit for disc throws), 21 Dec 2026
Script: unit_size.py, results in unit_size.txt. Method: the throws of 12-disc fits on PV001, Vase-2, Vase-3 and Vase-5 were snapped to whole multiples of a unit u (0.5–6 mm), then the other settings were refitted. The free-fit errors summed to about 95 µm.
- Units of 1 mm or less cost almost nothing, but sliding the grid off zero does just as well. The refit soaks up the rounding, so a unit that fine says nothing.
- For units of 2–6 mm, the zero-offset grid is *worse* than slid grids: 134–376 vs 121–188 µm. A real unit would make it better.
- The raw throws, 48 discs pooled across vessels, do not sit near whole multiples of any u tested (Rayleigh p 0.13–0.89).
- **Verdict: no sign of a standard unit in the disc sizes.** A machine with whole-unit discs would still work if the unit is about 1 mm or less, because the other settings absorb it.

## Full loss chain, settings to stone (loss_chain.py, loss_chain.txt)
Model: PV001, 8 discs, below the lip. The tool makes vertical runs at 72 angles, 5 deg apart. Every run carries the losses listed below.

Each run is scored two ways:
- steady error: the part common to every angle. One test cut and a re-tune removes it.
- left: the rest, which no re-tuning can remove.

Two scan-style measures are added:
- ripple: given as the change from the ideal 11.5 µm. The real scan scores 17 µm over this height range, so ripple here mostly measures the shape itself.
- bump: the median, over heights, of the largest departure round the jar from an off-centre plus oval fit. PV001 is 0.03 mm.

| Loss | Steady (tunable) µm | Left µm | Bump mm |
|---|---|---|---|
| Backlash 5 / 20 / 50 µm | 2 / 10 / 25 | 0 | 0 |
| Frame give 5 / 20 / 50 µm per mm of cut | 2 / 6 / 15 | 0.5 / 2 / 5 | 0.001 / 0.005 / 0.012 |
| Tool wear 10 / 50 / 200 µm per job | 6 / 30 / 118 | 3 / 14 / 58 | 0.005 / 0.023 / 0.093 |
| Follower stick-slip 2 / 5 / 10 µm | ~0 / 1 / 1 | 2 / 5 / 10 | 0.005 / 0.012 / 0.025 |
| Heat drift 5 / 20 µm | 0 | 3.5 / 14 | 0 |
| Realistic mix (20, 20, 50, 5, 10) | 36 | 13 | 0.028 |
| … plus 1 mm polish | 42 | 10 | 0.012 (ripple −4 µm) |
| Rough mix (50, 50, 200, 10, 20) | 133 | 51 | 0.101 |
| … plus 1 mm polish | 135 | 44 | 0.048 |

### Readings
- Backlash only shifts the outline the same way on every run, so it is fully tunable.
- Frame give is mostly tunable. Only the part that follows uneven rough-cut stock is left over.
- Tool wear is the largest loss. It also makes each angle cut a little proud of the one before, which gives a spiral or step at the seam. That shows up as round-the-jar bumps.
- Stick-slip and heat cannot be tuned out.
- A realistic machine, with a 50 µm tool-wear budget and no worse, gives about 0.03 mm bumps round the jar. That equals the PV001 scan. A rough machine gives 0.1 mm, which does not match PV001; even after polishing it is 0.05 mm.
- So the "lossless" assumption did hide something:
  - The machine needs tool wear held to about 50 µm per job or better: sharpen often, use a harder tool, or take light finishing passes.
  - It also needs stick-slip of 5 µm or less.
  - Backlash and frame give hardly matter, because the test-cut re-tune takes them out.
- The remaining shape error (about 10-13 µm left over) is below the 24 µm error of the disc fit itself.
