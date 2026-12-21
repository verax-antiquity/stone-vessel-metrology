# No Turing machine required: analogue machines that could make the most precise ancient Egyptian-style stone vases

*C. J. Tyrie, Verax Antiquity. ORCID [0009-0003-9218-1573](https://orcid.org/0009-0003-9218-1573)*

*Draft, December 2026. Part 4; builds on papers 1–3 ([1](https://doi.org/10.5281/zenodo.25420447), [2](https://doi.org/10.5281/zenodo.25420455), [3](https://doi.org/10.5281/zenodo.25420458)).*

> **Draft status.** Section text is first-pass. Numbers come from the files named in each section; items marked **TODO** still need a check or a figure.

## Abstract
- The most precise Egyptian-style stone vases in public scans (the "UnchartedX" set, privately held, of unrecorded find history) are round to 11–38 µm and have smooth outlines. It is often argued that only computer-controlled machining could produce them.
- We ask a narrower question: could a machine with **no digital or programmable computer** reach the measured precision? Analogue mechanical computation is allowed, and is central: pivots, index stops, templates, pantographs (multiplication), cam discs (addition of cosine steps) and a sprung strip (an analogue spline). We make no claim about who made the vases, or when.
- **Roundness.** A simulated ladder of five machines shows that a worn-in stone pivot, a 360-stop index plate, a guided slide and a rotary lap reach the UnchartedX numbers: oval 26 µm, out-of-round 37 µm, profile 15 µm. In the simulation the oval that remains is the pivot's own wobble copied into the work, which is consistent with the small, clean ovals of even the best vases (other causes are possible; section 8).
- **Outline.** Eight ways of storing the outline are fitted to the real scans, from a carved template to an automatic peg-board of cam discs. A thin strip sprung through pegs on a drawing, with 2–5 carved corner blocks for the tight bends and a 4:1 pantograph, gets all five UnchartedX outlines to 20–40 µm rms, with settings read straight off a drawing. Automatic cam-disc machines reach 12–24 µm, but with settings we found by computer fitting (section 6). A machine set by plain number knobs (8–10 arms on fixed pivots, 3 knobs each) reaches 24–68 µm, or 41–77 µm with realistic setting errors.
- Handles are left out of the machine claim: the scans show they were finished separately.
- So the measured precision can be reached without a stored-program digital controller (a Turing-complete computer). In simulation it can be achieved with stiffness, wear-in, many small steps, a fine abrasive, and special-purpose analogue mechanisms of a kind known from the Antikythera mechanism to Kelvin's tide predictor. This is one possible route, not the route, and it is a simulation result still to be tested physically.

## 1. Question and scope
The question started from a public disagreement (about 2023) with Mark Qvist, whose analysis argued that the vases embody geometric design that even modern CNC would struggle to replicate. Our counter-argument was that analogue machines — from Kelvin's tide predictor (1872) to the Michelson–Stratton harmonic analyser (1898) — compute curves mechanically, and that mechanical precision comes from how parts are made and worn in, not from computation.

This paper tests that counter-argument quantitatively. It is a feasibility study: every machine is simulated against the measured scans, and every machine uses components we judge historically plausible: hand-made parts, abrasive and patience. Some (a 360-hole plate, 5 µm abrasive, a 0.3 mm strip) still need to be demonstrated. We do not argue that any of these machines existed.

**What counts as computation here.** Several of the machines compute: a pantograph multiplies, cam discs add, a batten solves for the least-bending curve through its pegs. That is allowed. The line we draw is at a **stored-program, Turing-complete digital controller**. A cam or peg machine is "programmable" in the everyday sense, and that is allowed: it is a special-purpose analogue mechanism. (Any finite machine can be simulated by a Turing machine; our claim is only that none is needed in the shaping loop.) We also track a second, easily hidden kind: computation needed to *set up* a machine. Where our settings came from computer fitting, we say so, and section 6 discusses how they could be found without one.

**Assumptions.**
- The vases were worked vertically on a fixed axis and turned a step between passes (paper 2's working hypothesis for the Petrie jars; here only a design choice).
- A finishing stage (lapping, tumbling or hand polishing) follows shaping. Its effect is modelled for roundness, not for the outline.
- Handles and other non-round features were worked separately (section 6).

## 2. The target
What any method must reach, from papers 1–3:

| Feature | UnchartedX set | Source |
|---|---|---|
| Oval (2 per turn) | 11–38 µm, median 14 | paper 1; modref/compare.txt |
| Out-of-round, higher lobes | at or below scanner level | machine/lobes*.txt |
| Bore centred on outside | 0.02–0.16 mm | paper 3 |
| Outline | smooth; no flank dips | papers 2, 3 |
| Design ratios | none beat chance (π, φ, simple fractions) | ratios/findings_ratios.md |
| Scanner floor | ~6–15 µm | paper 1 §3.7 |

The last two rows matter. Below about 10 µm the scans cannot tell machines apart. And because no special ratios were found, a machine does not need to "know" π or φ: it only needs to copy a smooth curve.

## 3. Methods
**Data.** Outlines (radius against height, the oval removed) of PV001 ("Vase"), Vase-1, Vase-2, Vase-3 and Vase-5, from paper 3's pipeline (`analysis/wholeprofile/`). Petrie UC5408A is used as a contrast for the roundness ladder.

**Roundness simulations** (`analysis/machines/machines.py`, `analysis/analog/machine_error_sims.py`, `analysis/analog/lap_sim.py`). A blank is cut by a tool on a guide at N index stops per turn, with modelled pivot play, index error, tool-reach error and lapping. The result is measured the same way as the scans.

**Outline fits.** Each outline-storing machine is written as a model with its physical settings (bar lengths, peg positions, disc throws, strip stiffness). The settings are fitted to the scan by least squares, and scored by normal distance to the outline (rms and max, µm). Where a machine needs no fitting (batten), pegs are placed straight from the outline.

**Ranking rule** (for the ladder in section 5). Machines that use up no parts rank higher; then less work for about the same error; then less thought to set up, as a tie-break. The rule is a judgement, so every score is given in its own column for readers to re-rank.

## 4. Roundness: the first ladder
From `analysis/machines/DESIGNS.md` and `machines.txt`:

| | M1 | M2 | M3 | M4 | M5 |
|---|---|---|---|---|---|
| Pivot | wooden peg | worn-in stone pivot | same | same | better worn-in pivot |
| Stops per turn | 36 | 120 | 360-hole plate | 360 | 360 |
| Tool guide | hand template | template on a guide | guided slide | guided slide | slide + 1:5 pantograph |
| Finishing | none | none | none | rotary lap, 20 µm grit | lap, 5 µm grit |
| Oval (µm) | 392 | 149 | 33 | **26** | 8–24 |
| Out-of-round (µm) | 930 | 378 | 129 | **37** | 20–31 |
| Profile (µm) | 61 | 29 | 15 | **15** | 4 |
| Matches | rough Petrie | **Petrie** | between | **UnchartedX** | below scanner limits |

What each step adds:
- **More stops** shrink the facets: 150 stops leave 11 µm on a 50 mm radius, 360 leave 2 µm. A 360-hole plate can be laid out with dividers alone, and index error up to 0.2° barely matters.
- **A worn-in stone pivot** reduces play by being used: pivot and socket lap each other.
- **A guided slide** stops the tool's reach varying between stops. This is the largest single gain.
- **The rotary lap** takes the work to UnchartedX level (out-of-round 129 → 37 µm). Its limit is grit size, not machine precision.
- **The remaining oval is the pivot's wobble copied into the work** (30 µm in → 26 µm out; 10 µm in → 8 µm out). This accounts for the small, clean ovals in the UnchartedX set without any extra mechanism.

![Fig. 1](fig4/fig1_roundness_ladder.png)

*Fig. 1. Roundness ladder (simulated): oval and out-of-round at each step. The band shows the UnchartedX oval range (11–38 µm, paper 3); the dashed line shows the Petrie median oval (285 µm).*

## 5. Outline: the second ladder
### 5.1 What shape are the outlines?
A chain of smoothly joined circular arcs fits every outline to 5–20 µm with about 15 settings. A sum of sine waves (harmonic-synthesiser style) leaves 40–240 µm (`analysis/analog/findings_profiles.md`). This holds for modern, Petrie and UnchartedX vessels alike, so it describes smooth outlines in general, not one method. It does mean that machines which build curves from arcs, or follow a bent strip, suit the task, and wave-summing machines do not.

### 5.2 The machines
Any of these can sit on the M4 base and be followed by the lap. Ordered low to high by the ranking rule.

| | P0 template | P2 4:1 pantograph | P3 wrapping band | P5 batten + blocks | P1 radius bars | P3b rolling bar | P6b arc knobs | P4 peg board (discs) |
|---|---|---|---|---|---|---|---|---|
| Shape stored as | full-size template | 4× template | pegs; band wraps onto them | pegs on a 4× drawing + 2–5 corner blocks | 12 + 7 bar settings | pegs + seats on one bar | 8-10 arms: pivot across, up, length | 34 peg runs |
| Consumables | template per design | 4× template per design | copper band | thin metal strip | none | none | none | none |
| Setting up | carving | carving | fitting | **pegs on the drawing** | compass on drawing | fitting | knobs set to numbers | fitting |
| Settings came from | drawing | drawing | computer fit | drawing | drawing | computer fit | knob numbers (fitted here) | computer fit |
| Analogue computation in the machine | copying | ×¼ | arc chaining | least-bending curve | arcs | arc chaining | arcs from fixed pivots | sum of cosine steps |
| Work while cutting | none | none | 9 re-hooks | none | 19 resets | none | none (height stops) | none |
| Outline fit | template | template ÷ 4 | 8 µm (PV001) | **20–40 µm, all 5** | 12 µm (PV001) | 8 µm (PV001) | 24-68 µm; 41-77 with 0.1 mm errors | 12–24 µm (4 vases) |
| Weak point | bar wobble | pin play | radius only shrinks per hook-up | strip/block joins | hand settings | unproven | tight arcs at neck/lip | hard to programme |

![Fig. 2](fig4/fig2_batten.png)

*Fig. 2. P5: a batten sprung through pegs on a 4× drawing, with corner blocks for the tight bends, driving the tool through a 4:1 pantograph. The handle is finished by hand.*

![Fig. 3](fig4/fig3_peg_board.png)

*Fig. 3. P4 peg board: cam discs, each adding one raised-cosine step to the tool's reach, timed by the board as it moves with the tool's height.*

![Fig. 4](fig4/fig4_arc_knob.png)

*Fig. 4. P6b arc knobs: 8–10 arms on fixed pivots, each set by three number knobs (pivot across, pivot up, arm length). Height stops hand the tool from arm to arm.*

Drawings of all machines are in `analysis/machines/designs/`; animations are alongside each machine's findings.

### 5.3 The batten with corner blocks
The batten is the boat-builder's and draughtsman's tool: a thin strip held against pegs takes the smoothest curve through them. Pegs placed on a 4× drawing of the outline, about every 4 mm, are enough. Tight bends at neck, lip and foot (radii 0.5–1 mm) are beyond any strip that can be made, so carved corner blocks — single arcs — take them, and the strip runs onto each block tangentially.

| Vessel | rms / max (µm) | Blocks |
|---|---|---|
| PV001 | 20 / 161 | 4 |
| Vase-1 | 40 / 120 | 5 |
| Vase-2 | 22 / 120 | 4 |
| Vase-3 | 27 / 125 | 2 |
| Vase-5 | 30 / 188 | 2 |

The strip must bend to a 5 mm radius at full size, which on a 4:1 pantograph means about 0.3 mm of seasoned wood or 0.12 mm of bronze. Peg placement error of 0.1 mm on the board becomes about 25 µm on the jar. The worst points sit at strip/block joins, where slope is continuous but curvature jumps; a short finishing pass removes them. (`analysis/machines/batten/`.)

### 5.4 Automatic machines: cam discs
Round discs, each turned half a turn (or a full turn, "over the top") by a run of pegs in a moving board, push stacked slides whose sum sets the tool. With height tied to the board, 12 discs fit Vase-2, -3 and -5 to 12–24 µm, and 16 discs fit Vase-1 to 38 µm; PV001's sideways lip defeats a single pass. Tolerances of ±0.05 mm on peg starts and ±2° on the detents give about 24 µm. The catch is programming: the settings come from a fit, and a rule that needs no calculation takes 5–10 times as many discs. (`analysis/machines/cams/FINDINGS.md`.)

### 5.4a Losses from settings to stone
The disc machine was then simulated with the losses a real machine would have (`analysis/machines/cams/loss_chain.py`):
- backlash;
- give in the frame, following the depth of cut;
- tool wear;
- stick-slip in the follower;
- heat drift;
- polishing afterwards.

Losses that are the same on every run (backlash, most frame give, the average effect of wear) are removed when the operator re-tunes after a test cut. The losses that remain decide the result.

With a realistic budget (backlash 20 µm, give 20 µm per mm of cut, wear 50 µm per job, stick-slip 5 µm, heat 10 µm), the machine leaves about 13 µm of shape error that cannot be tuned out. Its bumps round the circumference are 0.028 mm, matching PV001 (0.03 mm). A rough budget gives 0.10 mm, or 0.05 mm after polishing, and does not match.

The machine is therefore feasible only if tool wear is held to about 50 µm per job and stick-slip to about 5 µm. That means frequent sharpening, a hard tool, or light finishing passes. Backlash and frame give hardly matter.

![Fig. 6](fig4/fig6_loss_chain.png)

*Fig. 6. The full loss chain on three machines: median bumps round the jar under realistic and rough losses, against the PV001 scan (0.03 mm).*

The same losses were applied to the batten and arc-knob machines (`analysis/machines/loss_chain_all.py`), together with the effects special to each:
- for the batten, the bent strip creeping during the job;
- for the arc knobs, a fresh hand-over error at each arc join on every run.

With the realistic budget, all three machines give round-the-jar bumps of 0.025-0.029 mm. Neither special effect changes the result much: the batten's creep was harmless up to 100 µm, and hand-over errors up to 50 µm add at most 7 µm of shape error.

The limit is therefore set by the cutting stage, mainly tool wear, and not by how the outline is stored. The batten is slightly better, because its 4:1 pantograph divides play and jitter by four.

### 5.5 Arc knobs: settings as numbers
The outlines are well described by 8–10 arcs. In P6b each arc is an arm on its own pivot, set by three knobs (pivot across, pivot up, arm length) on cross-slides with scales. A height rod hands the tool from arm to arm. Because every arc is placed from its own pivot, setting errors stay local:

| Vessel | Arms (knobs) | Ideal | Board errors 0.1 mm | 0.2 mm |
|---|---|---|---|---|
| PV001 | 10 (30) | 68 | 77 | 97 |
| Vase-2 | 8 (24) | 48 | 60 | 84 |
| Vase-3 | 8 (24) | 58 | 68 | 90 |
| Vase-5 | 8 (24) | 24 | 41 | 70 |

(rms µm on the jar.) A first design that built the curve by adding up turning (a steered trolley, settings as steering angle and distance) failed: small errors accumulated to 0.2–1.3 mm. The lesson for any analogue curve machine is to place each piece from a fixed reference. The knobs carry design choices (bulge, shoulder, neck, lip), so no drawing is needed; a straight section is a knob turned to a very large radius. (`analysis/machines/arcknob/`, `analysis/machines/knobs/`.)

### 5.6 Also tried

| Method | Result | Why rejected |
|---|---|---|
| Sum of sine waves | 40–240 µm | outlines are arcs, not waves |
| Conics, rolling curves, blends | worse than arcs | — |
| Stepped pivot settings | no steps found | radii continuous (weak test) |
| Four-bar linkage | 3 linkages: 90–170 µm | wrong curve family |
| Steered trolley (arc knobs by dead reckoning) | 170–1300 µm with realistic errors | errors accumulate |
| Standard-curve kit | 3–10× the free fit | no shared set |
| Lever-ratio discs | 12 discs, 14 µm | an over-elaborate template |
| Two-pass lip machine | lip 6–10 µm | extra pass for one feature |
| No-calculation disc rule | 64 discs for 37 µm | 5–10× the discs |
| Standard unit for disc sizes | no unit | — |
| Batten without blocks | strip would need to be 6–15 µm thick | not makeable |

### 5.7 Do the arcs show how the outline was made?
The outlines fit well as chains of circular arcs, but so do the handmade and Petrie vessels (5.1). A good arc fit does not on its own point to any method. We therefore scored every outline three ways:
- curvature step-likeness: whether the curvature jumps between levels, as arcs joined end to end would make it;
- ripple: the rms left after a smooth fit with knots every 4 mm;
- strength of any regular period: wavelengths 0.5 to 4 mm, measured against the median power in that band, where noise alone scores 5 to 10.

The same scores were applied to synthetic controls built on the PV001 shape (Table 5.7; `analysis/analog/fingerprint.py`).

| | Step | Ripple (µm) | Period |
|---|---|---|---|
| Smooth generator (cam discs, peg board, batten) | 0.31 | 1.9 | 7 |
| CNC straight-line moves (G01), 1 mm / 2 mm | 0.43 / 0.49 | 3.0 / 4.4 | 19 / 117 |
| CNC ball-nose cutter, 0.5 mm stepover | 0.31 | 2.8 | 255 |
| Hand facets 2-8 mm, then sanded | 0.37 | 13.2 | 78 |
| UnchartedX, clean scans (PV001, Vase-5) | 0.36-0.39 | 3.4-5.6 | 17-36 |
| Modern CNC vessels, median (n = 41) | 0.33 | 3.5 | 27 |
| Handmade (n = 36) / Petrie (n = 49), medians | 0.36 / 0.32 | 9.7 / 8.4 | 33 / 40 |

The clean UnchartedX scans are as smooth as modern machined vessels. They show neither the ripple and period of hand faceting nor those of a faceted template rounded by hand.

The CNC methods of the 1970s and 1980s cut in straight-line and arc moves (G01 and G02/G03), and their CAM software fitted curves with arc pairs (biarcs); true spline paths came only in the 1990s and 2000s. Those methods would be expected to leave a regular chord or stepover period, and none is seen. Polishing can remove such a period, so CNC is not ruled out by this test, but it is not indicated.

The measurements fit best with a smooth continuous generator, as in the disc, peg-board and batten machines, or with any method followed by polishing. The arc fits describe the shape; they are not evidence that it was made as separate arcs.

With the lip, neck and base cropped, PV001 and Vase-5 score a ripple of 2.7-2.8 µm, close to the smooth control (1.9 µm). Their bumps round the circumference are 0.03-0.05 mm (median).

Vase-2 and Vase-3 behave differently. Their ripple of 26-32 µm is not caused by the handles: they are rough at every height, with 0.5-0.7 mm bumps round the circumference that an off-centre plus oval fit cannot explain. These files cannot tell whether that roughness is in the vessel or in the scan, and both are left out of the reading above.

Also left out:
- Vase-1, whose raised ribs repeat at a regular spacing and so give a strong period;
- the poor second captures Vase-2B and Vase-3B.

Scores and method: `analysis/analog/fingerprint_masked.py`.

![Fig. 5](fig4/fig5_fingerprints.png)

*Fig. 5. Method fingerprints. Synthetic controls on the PV001 shape (grey), clean UnchartedX scans with the lip and base cropped (blue), and the medians of the scan groups (dark). The shaded band marks the period strength that noise alone gives.*

## 6. Setting the machines without a computer
The batten, radius bars and templates take their settings straight from a drawing. The cam-disc, wrapping-band and rolling-bar machines do not: we found their settings by least-squares fitting on a computer. An ancient maker would need another way. Options to develop (**TODO**):
- **Two machines, as with tides.** Kelvin's tide work used one machine to *analyse* records into components (the harmonic analyser, an integrator) and another to *predict* (the tide predictor, a summing machine). Here an analysing device would trace a master drawing and output disc settings, and the disc machine would then cut the jar.
- **Windowed moment analyser (suggested by review).** A stylus follows the master drawing; over each window a planimeter or disc-and-wheel integrator (Amsler 1854; Thomson 1876) reads the area, first moment and second moment of the change in radius. Those give each disc's throw, start and width directly. A harmonic analyser on its own would give the wrong parameters, because the discs are local steps, not sine waves.
- **Arc-first, then a table.** Find arc centres and radii on the drawing by compass (the outlines are arc chains), then pick disc settings for each arc from a pre-made table or set of standard cams.
- **Local differences.** A stylus traces the drawing and a pair of dividers reads the change in radius over each window; each reading sets one disc. This needs no maths but 5–10× the discs (section 5.4).
- **Trial and correction.** Cut a test piece, compare it with a template with feelers, shift the peg runs, repeat. The machine and template together do a physical least-squares fit.
- **Integrating devices.** Disc-and-wheel integrators (Thomson 1876) and planimeters measure areas and moments mechanically, which is enough to place a step of the right size and width.

## 7. Handles and other features
The handles are not part of the machine claim. Handle dips, rounded edges and uneven sides (papers 2, 3) point to separate handwork after the body was shaped. A second peg lane can reproduce the Vase-5 lug (36 µm rms, 7 blocks) as a demonstration, but we do not claim it was done that way. Vase-1's ribs sit on an axis tilted ~0.45° from the body, which also points to a separate set-up.

## 8. Discussion

### 8.1 What the results show, and what they do not
The claim is about whether such a machine is sufficient: a simulation shows the vessels' measured precision is within reach of special-purpose analogue mechanisms built from parts of ancient type. It is not a claim that this is how they were made. Three separate results support it:
1. The roundness ladder reaches the UnchartedX figures with a worn-in pivot, an index plate and a lap (section 4).
2. Several ways of storing an outline (batten, cam discs, arc knobs) reproduce the measured outlines to within 12-40 µm rms, below the scanner's useful floor for outline shape (paper 1).
3. A full error chain from settings to stone, with backlash, frame give, tool wear, follower stick-slip, heat drift and polishing, still gives round-the-jar bumps of 0.025-0.029 mm. That matches PV001 (0.03 mm), provided tool wear is held to about 50 µm per job (section 5.4a).

None of this shows who made the vessels, when, or with what. The work also asks what the vessels themselves indicate about method (section 5.7). The clean scans have the ripple of a smooth continuous generator, about 3 µm. They show neither the faceting of handwork nor the regular stepover of 1970s-80s CNC. Polishing could remove either signature, so the test favours no method strongly.

### 8.2 Computation
Several of the machines do compute: the pantograph multiplies, the cam discs add cosine steps, and the batten solves a spline problem physically. The question was never whether computation was involved. It was whether a stored-program, Turing-complete controller was needed, and on the evidence here it was not. A machine with fixed settings computes one class of shapes. Changing the settings changes the shape, but nothing in the machine executes a program.

### 8.3 Where the settings come from
This is the weakest link. The cam-disc and arc-knob settings were found by computer fitting. Section 6 gives routes without a computer:
- arc-first layout with compass and template;
- slope differencing with a ruler (section 5.4);
- a windowed moment analyser of the tide-predictor kind;
- trial cuts with correction.

None of them has been carried out. The batten avoids the problem, because its pegs are read straight off a drawing, and it is the strongest candidate for that reason.

The fair test is to derive settings by one of these routes from a drawing alone, then score the result against the scan.

### 8.4 The losses that matter
- Removed by re-tuning after a test cut: backlash and most frame give, because they are the same on every run.
- Not removable, and therefore the real limit: tool wear (it makes each angle cut slightly proud of the last), follower stick-slip and heat drift.
- The batten is slightly better than the other machines, because its 4:1 pantograph divides play and jitter by four.
- The machine type matters less than the cutting stage. Any machine of this class needs a hard, frequently dressed tool and light finishing passes.
- Precision of this kind comes from stiffness, wear-in, many small steps, fine abrasive and time, not from computation.

### 8.5 Objections and how to test them
| Objection | Test |
|---|---|
| No physical rig | Build the batten and pantograph with a lap. Cut plaster, then soft stone, and scan the result. |
| Settings fitted by computer | Derive settings from a drawing by a section 6 route and re-score. |
| Overfitting | Count the settings. Fit four vases and predict the fifth. |
| Scan provenance and metrology | Use paper 1's limits. Nothing below about 10 µm is claimed. |
| Plausibility of the parts | Make and measure a 360-hole index plate and a worn-in stone pivot. |
| The oval need not come from pivot wobble | Alternatives: eccentric chuck, oval master, blank centring, lap kinematics, scan-axis error. Bump direction against handle position might separate them. |

### 8.6 What is missing
- **Roundness ladder:** trued and charged laps (coarse then fine), steady rests, and internal laps or hones for the bore. A continuous-rotation lathe would remove facets, but it conflicts with the vertical-working assumption we started from.
- **Outline ladder:** a copying lathe with a 1:1 master (Blanchard, 1818), an ellipsograph, a radius-turning arm, and exact-arc linkages (Peaucellier). For arbitrary arc chains none of these looks likely to beat the batten, and the four-bar linkage tested worst of all.
- **Ranking:** the ladder order weights consumables, then work, then thought. The scores are given so readers can re-weight them.
- **Handles:** left out, because the scans show they were finished separately (section 7).
- **Vase-2 and Vase-3:** rough round the circumference at every height (0.5-0.7 mm), so they are left out of the fingerprint reading. It is not known whether the vessels or the scans are at fault.

### 8.7 What would falsify the claim
- A feature no machine in the ladders can make, such as a sharp undercut on axis.
- Errors below the grit limit of the lap.
- Round-the-jar residuals with a regular stepover or chord period too strong for polishing to have removed.
- A physical rig that cannot reach 0.03 mm round-the-jar bumps with the tool-wear control described here.

## 9. Conclusion
A digital controller is not needed to reach the precision measured on the best UnchartedX vessels. In simulation, a worn-in pivot, an index plate and a lap give the roundness. A sprung strip through pegs, with corner blocks and a 4:1 pantograph, gives the outline to 20-40 µm, with settings read off a drawing.

When realistic losses are included, the limit is set by tool wear at the cutter, not by how the outline is stored. The vessels' own surfaces show nothing that requires CNC, and nothing that requires handwork either. What a craftsman would have needed are stiffness, patience, a well-kept tool and a few mechanical ideas known from antiquity onward, not a computer.

The next step is a physical rig.

## Data and code
All scripts and results: [stone-vessel-metrology](https://github.com/verax-antiquity/stone-vessel-metrology) (**TODO:** copy paper-4 code over and cite the release DOI).

## References

**This series**
- Tyrie, C. J. (2026). What can public 3D scans of ancient stone vessels measure? Scanner limits, artefacts and tests. Preprint, part 1. Zenodo. https://doi.org/10.5281/zenodo.25420447
- Tyrie, C. J. (2026). Worked vertically, not lathed: shape evidence from 3D scans of Petrie Museum predynastic stone jars. Preprint, part 2. Zenodo. https://doi.org/10.5281/zenodo.25420455
- Tyrie, C. J. (2026). Two populations of stone vessels? Excavated Petrie jars against privately held "UnchartedX" vases. Preprint, part 3. Zenodo. https://doi.org/10.5281/zenodo.25420458

**Precision and analogue computation**
- Moore, W. R. (1970). *Foundations of Mechanical Accuracy*. Moore Special Tool Company.
- Evans, C. (1989). *Precision Engineering: An Evolutionary View*. Cranfield Press.
- Thomson, W. (1881). The tide gauge, tidal harmonic analyser, and tide predicter. *Minutes of Proceedings of the Institution of Civil Engineers* 65, 2–25.
- Michelson, A. A. & Stratton, S. W. (1898). A new harmonic analyzer. *American Journal of Science* 5, 1–13.
- Freeth, T. et al. (2006). Decoding the ancient Greek astronomical calculator known as the Antikythera Mechanism. *Nature* 444, 587–591.
- Holtzapffel, J. J. (1884). *Hand or Simple Turning: Principles and Practice* (Turning and Mechanical Manipulation, vol. 4). Holtzapffel & Co.
- Blanchard, T. (patented 1820). Lathe for turning irregular forms (the copying lathe). United States patent.
- ISO 6983-1 (1982). Numerical control of machines: program format and definition of address words (G-code, including G01 linear and G02/G03 circular interpolation).

**Egyptian stone vessels**
- Stocks, D. A. (2003). *Experiments in Egyptian Archaeology: Stoneworking Technology in Ancient Egypt*. Routledge.
- Fomitchev-Zamilov, M. (2025). A metrological method for manufacturing quality assessment and classification of ancient Egyptian stone vessels. *npj Heritage Science*. https://doi.org/10.1038/s40494-025-02196-7
- Zhang, Z. (2026). Form error scales with size in predynastic Egyptian stone vessels but not in lathe-turned vessels (v2). Zenodo. https://doi.org/10.5281/zenodo.24777603
- ArcSci (2025). PV001 analysis report, v01.20. https://arcsci.org/pdf/PV001_v01.20.pdf
- Qvist, M. (2023, preface added 2025). Abstractions set in granite. https://unsigned.io/granite-artefact/

**Data (CC BY 4.0 unless stated)**
- ScanCivilization (2026). Petrie-0525: 3D scans of ancient Egyptian stone vessels from the Petrie Museum (Keyence VL-500). Zenodo. https://doi.org/10.5281/zenodo.24487860
- ScanCivilization (2026). Modern Reference: 3D scans of handmade, machined and replica vessels. Zenodo. https://doi.org/10.5281/zenodo.24487885
- ScanCivilization (2026). Manchester: 3D scans of objects and vessels from Manchester Museum. Zenodo. https://doi.org/10.5281/zenodo.24487873
- ScanCivilization (2026). Maximus Energy: 3D scans of ancient Egyptian stone vessels. Zenodo. https://doi.org/10.5281/zenodo.24487877
- "UnchartedX" vase scans (PV001/Vase, Vase-1, -2, -3, -5): made public through UnchartedX (Ben van Kerkwyk), https://www.youtube.com/@UnchartedX; scanned by the Artifact Foundation. Offered open for research use when downloaded; not redistributed.

**Code**
- Tyrie, C. J. (2026). *stone-vessel-metrology*. Verax Antiquity. https://github.com/verax-antiquity/stone-vessel-metrology (MIT licence). Figures: `papers/fig4/make_figs.py`.
