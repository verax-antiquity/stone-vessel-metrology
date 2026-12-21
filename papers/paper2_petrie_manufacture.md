# Vertical working on Egyptian predynastic stone jars: shape evidence from 3D scans of the Petrie Museum collection

*C. J. Tyrie, Verax Antiquity. ORCID [0009-0003-9218-1573](https://orcid.org/0009-0003-9218-1573)*

*Preprint, version 2, December 2026. Part 2 of 3; cites paper 1 for scanner limits. [doi:10.5281/zenodo.25487627](https://doi.org/10.5281/zenodo.25487627) (all versions: [10.5281/zenodo.25420454](https://doi.org/10.5281/zenodo.25420454))*

## Abstract
Two earlier studies of the same Petrie scans found that the jar outsides were not lathe-turned (Fomitchev-Zamilov 2025).
Zhang (2026) found that their form error matches modern handmade vessels and grows with size, unlike lathe work (Zhang 2026).
Both point to hand-guided abrasion, but neither could say how the hand work was done, and a direct test for traces
of rotation failed validation (Zhang 2026, H4/H5). We ask that next question.
We analysed 3D scans of 20 Egyptian predynastic (mostly Naqada II, about 3500–3200 BC) stone jars from the Petrie Museum
(Keyence), and 9 later Egyptian pieces from the same museum on a second scanner (Revopoint), reported separately.
- The predynastic jar outsides are 95 to 1020 µm oval (median of objects 380 µm; two axis-fit failures excluded).
  That is well above what the scanner can measure (reference balls 2 to 8 µm; differences under about 40 µm not
  significant, paper 1). The level is close to modern handmade vessels (median 180 µm) and above machined ones
  (median 37 µm), but the groups overlap: 13 of 29 machined vessels are also over 40 µm, up to about 200 µm. Oval
  size alone does not show hand work.
- Bores are straight holes on their own axis, offset 0.24 to 1.7 mm from the outside axis (8 jars with enough inside
  coverage), with the thin side at the same angle all the way up. How they were cut is not shown by the scans.
- We built fake jars of known method (lathe, random hand abrasion, vertical passes, lathe blanks finished by vertical
  passes, oval-chuck and two-lobe lathes) on each real jar's own scan geometry. Of four proposed signs, one, an oval
  that grows and shrinks with the bulge of the body (V3), is near absent in random hand work (0 to 7% of fakes) and in
  every lathe without a shaping template, and near universal (90 to 100%) once vertical passes remove 0.2 mm or more.
  It is absent from all real modern vessels with handles that we scored (0 of 18 handmade, 0 of 8 machined).
- Three jars carry it strongly (UC5408A, UC15607, UC14996); four more carry it weakly or for other reasons. On the
  three, the sign is consistent with broad vertical passes up the flanks beside the handles, two positions 180° apart,
  removing about 0.3 to 1.5 mm at the bulge. That is shaping, not light finishing of a turned blank. Whether a blank
  was first turned cannot be told; a purpose-built two-lobe lathe with a height template also makes the sign.
- The other jars are undetermined: their signs are also made by random hand work.
- One later Revopoint bowl, UC41211, has an outside 720 to 860 µm oval around an interior round to 38 to 56 µm.
  It is a single capture and a stitching error is not yet ruled out.
- As a plausibility statement, not a test: everything observed is within reach of a template or guide, the jar
  turned by hand between passes, abrasive, and a tube or boring drill.

## 1. Background and question
- **What is known.**
  - Fomitchev-Zamilov (2025) measured roundness and concentricity on these scans and classed the Petrie outsides as
    not lathe-turned, with insides rounder but off the outside axis.
  - Zhang (2026) re-implemented that quality measure independently and ran pre-registered tests. Petrie form error
    grows with size (log-log slope 1.29), lathe-turned reference vessels' does not (-0.04), and its level matches
    modern handmade vessels (median 354 vs 345 µm, about five times the lathe group).
  - Zhang concludes that the precision was "reached by an abrasive, hand-guided process", without identifying the tools.
- **What is open.**
  - "Hand-guided" covers very different workshop practices. The jar might be rubbed freely all over, turned on a
    fixed axis with a hand-held cutter (one of Fomitchev-Zamilov's hypotheses), or worked in vertical passes up the
    sides with the jar turned between them.
  - Zhang's test for traces of rotation did not separate lathe-turned from handmade surfaces in validation, so it
    could not decide.
- **Our question.**
  - Does the *pattern* of error, not just its size, show how the hand work was done? Specifically: were the jars
    worked vertically, with passes up the flanks tied to the handles?
  - Could the whole process be done with simple machines?
- **Approach.**
  - We use shape signs whose behaviour we first check on fake jars of known method, built on each real jar's own
    scan geometry.
  - Every result is checked against the scanner limits of paper 1.
- **Terms.** *Lathe*: the jar spins on a fixed axis against a cutter, which makes it round about that axis.
  *Machined*: the ScanCivilization class of modern vessels made with machine tools, which can be held oval by
  fixturing. *Vertical working*: passes up the height of the body at fixed positions around it, the jar turned
  between them.

## 2. Material
- Petrie-0525 (Keyence): 20 predynastic jars. This is the sample for all predynastic claims.
- Petrie-1225 (Revopoint): 9 later pieces (UC6347, UC41381, UC15682, UC26282, UC18648, UC19201, UC7707, UC7708,
  UC41211), median oval 164 µm (68 to 844). They are on a different scanner with no repeat captures (paper 1) and are
  reported separately.
- Known-method controls: ScanCivilization Modern Reference, 30 machined, 27 handmade and 6 replica vessels
  (Keyence), the same set used by Fomitchev-Zamilov (2025) and Zhang (2026). One machined vessel fails the axis fit,
  leaving 29. V2 to V4 need handles, so they are scored on the 8 machined and 18 handmade vessels with handles.
  The replicas are covered in paper 3.
- Catalogue (UCL Collections Online):
  - stone: basalt 15, diorite 2, andesite porphyry 1, porphyry 1;
  - period: almost all Naqada II;
  - find spots: Naqada tombs incl. T16, T20, B99, 100, 1207, 1782;
  - condition: rims damaged on 9.
- Scanner limits and test rules follow paper 1.

## 3. Methods
- Out-of-round grids: the outer radius in each 1 mm slice at 1440 angles, about the fitted axis, handles left out.
- *Oval*: in each slice, the amplitude of the 2-per-turn Fourier term (half its peak-to-peak), then the median over
  slices; one value per scan, and per object the median over its scans. *Off-centre* is the 1-per-turn term.
  This is not the same measure as Zhang's form error (which includes all terms), so Zhang's 354 µm handmade median and
  our 180 µm are not comparable numbers.
- *Wall map*: wall thickness in 5° bins on 1 mm slices. The bore offset is the 1-per-turn wall variation; the
  *steadiness* of the thin side is the length of the mean unit vector of its direction over the slices (1 = the
  same angle all the way up, 0 = random).
- Four signs scored per jar:
  - V1: median oval above 40 µm, the smallest real difference between captures (paper 1);
  - V2: the oval's direction within 25° of the handle line or of its perpendicular;
  - V3: the oval follows the bulge: correlation between slice radius and slice oval above 0.6, and the radius at which
    a straight-line fit gives zero oval lies within the lowest quarter of the jar's radius range (near the waist);
  - V4: flank dip: mean radius 25 to 55° from the handles at least 40 µm below the radius 70 to 110° from them.
  Signs were scored by script, not by eye, with the same thresholds on every vessel.
- **Fake jars on each real jar's grid** (40 per kind), with the scan's real gaps and scanner-like bow, oval and noise:
  - LATHE (round);
  - HAND (random abrasion);
  - VERT (flank passes on a round blank);
  - added for this version: LATHE+VERT at set depths (a round blank finished by the same passes, deepest removal
    0.02 to 1 mm), OVAL-CHUCK (constant oval, 0.1 to 0.4 mm), TWO-LOBE (oval in proportion to the radius) and
    TWO-LOBE with a height template (oval in proportion to radius minus waist radius), 30 each (`analysis/machine/lathe_finish.py`).

  Stress tests used weak passes, 3 times larger random work, a lathe jar held oval, and 10 to 40% missing data.
- Half-jar test: fit the pass geometry on one handle's half, then score it on the unseen half. The score is the rms
  misfit on the unseen half in µm; random-work fakes fitted the same way give the comparison.

## 4. Results

### 4.1 Out of round
- Every Petrie jar is out of round well above the scanner limit (V1 on all). As 4.1.1 shows, this alone does not
  exclude a machine.

### 4.1.1 Check on vessels of known method (ScanCivilization Modern Reference; `analysis/modref/findings_modref.md`)
| | Machined | Modern handmade | Petrie |
|---|---|---|---|
| oval, median per object | 37 µm (6 to 200) | 180 µm (58 to 500) | Keyence 380 µm (95 to 1020); Revopoint 164 µm (68 to 844) |
| V1 oval > 40 µm | 13/29 | 27/27 | 29/29 |
| V2 oval along handles (handled only) | 3/8 | 11/18 | weak |
| **V3 oval follows the bulge** | **0/8** (handled) | **0/18** (handled) | **7/29** (3 strong) |
| V4 flank dip (handled only) | 1/8 | 3/18 | |

- **V3 holds on real vessels**, though on small numbers: no modern handmade or machined vessel with handles shows it.
- The 7 Petrie objects with V3 are UC5408A, UC15607 and UC14996 (strong, repeating in every capture); UC4978 and
  UC5607 (weaker, r 0.69); UC15581 (rough, probably damage); and UC18648 (Revopoint, no handles, so the
  handle-based checks do not apply).
- **V1 alone does not rule out a machine.** Real machined vessels can be 50 to 200 µm oval, which our ideal lathe
  fakes did not allow. These ovals are real shape, not scanner or method error: the same pipeline gives 6 to 7 µm on
  the best machined vessels, and their directions are random between vessels (not tied to the scanner), don't grow
  with size, and repeat across captures. They keep one size and direction up the whole vessel, as clamping or fixturing would, which is why V3
  stays at zero on them.
- V2 is as common on modern handmade (61%) as chance predicts, as the fakes showed.
- Our ideal lathe fakes never score on any sign; real machined vessels do score V1, V2 and V4 at times, so the real
  vessels, not the ideal fakes, are the control for those signs.
- Bores sit on their own axis. Wall maps of 8 jars show a 0.24 to 1.7 mm offset, with the thin side steady (0.99 to
  1.00) up the jar in 6 (UC5607 0.12, UC6226 0.75). Fakes recover set offsets of 0.1 to 1 mm within 3 µm; the
  1.7 mm case is beyond the tested range.
- In jars with enough inside coverage, the insides are rounder (28 to 91 µm) than the outsides of the same jars
  (110 to 370 µm).

### 4.2 Which signs discriminate
| Sign | Lathe fakes | Random hand fakes | Vertical fakes |
|---|---|---|---|
| V2 oval locked to handles | 0% | 52 to 72% | 100% |
| V3 oval follows bulge | 0% | 0 to 7% | 90 to 100% |
| V4 flank dip | 0% | 35 to 50% | 100% |

V2 and V4 are more common in vertical fakes but also common in random hand work. V3 is the only sign that is both
near absent in random hand work and near universal in vertical work. It survives every stress test (weak passes,
larger random work, 10 to 40% missing data).

### 4.2a Lathe blanks finished by vertical passes, and oval lathes (new in version 2)
The VERT fake already starts from a round blank, so "turned, then finished vertically" is the same model; what
changes is how deep the passes go. Per cent of fakes scoring V3, across the five test jars (`lathe_finish.txt`):

| Fake | V3 | oval made |
|---|---|---|
| lathe blank + passes 0.02 mm deep | 0% | 12 to 20 µm (scanner level) |
| + 0.05 mm | 0% | 18 to 25 µm |
| + 0.1 mm | 7 to 50% | 36 to 45 µm |
| + 0.2 mm | 93 to 100% | 73 to 92 µm |
| + 0.4 mm and 1 mm | 100% | 144 to 451 µm |
| oval chuck (constant oval) | 0% | 199 to 277 µm |
| two-lobe lathe (oval in proportion to radius) | 0% | 136 to 278 µm |
| two-lobe lathe with a height template | 100% | 251 to 423 µm |

- The oval made is about 0.4 times the deepest removal. Light finishing of a turned blank does not make V3.
- The strong jars' ovals (550 to 680 µm; UC14996 118 µm) imply vertical removal of about 1.5 mm and 0.3 mm at
  the bulge. That is shaping.
- So V3 shows that the final body shape was set by vertical passes. It cannot tell whether a blank was turned first.
- A two-lobe lathe with a template that sets the oval by height also makes V3. That is a purpose-built machine, and
  it is not excluded by these scans.

### 4.3 Three vertically worked jars
- **UC5408A, UC15607, UC14996** carry V3 (correlation of slice radius with slice oval r 0.97 on the first two).
- UC5408A and UC15607:
  - oval 550 to 680 µm, narrow along the handle line, repeating between captures to 5 to 10% of its size and 1 to 4° in direction;
  - a broad sunken band up each flank beside each handle, deepest at the belly (1.2 to 1.6 mm at peak), one side
    1.5 to 4 times deeper, the same turning side at both handles;
  - the rest of the surface smooth, with local lumps of 37 µm (rms after removing terms up to 4 per turn, smoothed over 3 mm; near the scanner limit for lumps, paper 1).
- **Best-fitting model:** a pass 150 to 220° wide, centred 20° off each handle, pressed hardest at the bulge,
  running the full body height, at two positions 180° apart. This is a model fit; the turn between positions
  could also be two tools or a re-mounting.
- **Half-jar test:** a fit on one half predicts the other half (misfit 1 to 3 µm rms, against 50 to 70 µm for
  random-work fakes). It works moderately on UC4356 (no V3) and fails on UC6226. Two to three jars is a small test.
- **Not wear, damage or processing:** the surface texture in the band matches elsewhere, and chips (connected patches more than
  0.1 mm or 4 noise widths below a robust smooth fit, `analysis/damage/`) cover under 3% of the surface. The oval is present in
  the raw scanner views (paper 1).

### 4.4 The other jars
- Most jars have an oval and flank dips that random hand abrasion also produces.
- They are not lathed (4.1), but they don't show vertical working either.
- The honest summary:
  - three with the final shape set by vertical passes;
  - the rest undetermined: they are neither shown to be lathed nor shown to be worked vertically.

### 4.5 Workmanship varies
Loose groups, by eye:
- **Tight and smooth:** oval 70 to 165 µm, mostly small jars.
- **Big clean oval:** UC5408A and UC15607.
- **Rough:** probably damage (UC5607, UC6226, UC15581, UC15658, UC7707).
- **Large jars in between.**

Two jars from the same tomb (UC4354, UC4356) fall in different groups. Stone, size and damage are not yet separable.

### 4.6 UC41211: a round cavity in an oval bowl
- The 148 mm bowl's exterior is 720 to 860 µm oval in a steady direction, and does not follow the bulge.
- The interior, in the same frame, is round to 38 to 56 µm.
- The rim join between the two scanned shells is rigid and runs all the way round, so it can't set an oval.
  The scanner's ball is 2.4 to 7.4 µm.
- If not a stitching error in the exterior capture, it shows the clearest separation of cavity and outside working.

### 4.7 No design rules found
- No π, golden-ratio or simple-fraction proportions, against a fair random baseline.
- An earlier handle-height result is retracted.
- No common size unit was found.
- Bases are square to the axis within 0.5°, and look like the reference face.

### 4.8 Methods ruled out
- Fixed-axis lathe as the final shaping step on the three strong jars (their oval follows the bulge; plain, oval-chuck
  and two-lobe lathes do not make that). Not ruled out for the other jars, and not ruled out as a first step.
- Indexed milling into a polygon: a stop pattern of facets would show above the scanner limit (paper 4's fingerprint
  test), and doesn't.
- Rigid full-height passes at many stops: real errors fade within 1 to 3 cm.
- Rolling or centreless rounding: no odd-lobe pattern.

## 5. Reading
1. The outline was controlled tightly: smooth curves fit it to 3 to 47 µm rms, suggesting a template or guide.
2. On the three strong jars, the final body shape was set by broad vertical passes beside the handles, at two
   positions 180° apart, removing up to about 1.5 mm. Whether the blank was turned first is not shown.
3. The bore was cut separately on its own straight axis, and is rounder than the outside.
4. The surface was finished by abrasion. No tool marks or stop pattern are seen above the scanner limit; finer marks
   cannot be judged (paper 1).

As a plausibility statement, not a test of method: all of this is within reach of a template, the jar turned by hand,
abrasive sand and a tube or boring drill.

## 6. Caveats
- Only three strong cases, and small modern control groups (8 machined and 18 handmade with handles).
- No significance tests: group medians and percentages are descriptive.
- The vertical fakes use our own pass model. V3 rules out the alternatives we tested, not every conceivable one; a
  two-lobe lathe with a height template makes it too.
- There is no modern handled control scanned on the Keyence.
- UC41211 is unconfirmed without its native Revopoint project, and is a single capture.
- The Revopoint pieces are later and are not used for the predynastic claims.

## 7. What would settle it
- Modern jars made by known methods (lathe vs vertical), scanned on the same scanners.
- The npj machined and handmade sets, and ArcSci's CNC vessels.

Sources in the code repository: `analysis/machine/findings_vertical.md`, `findings_checks.md`, `findings_bores.md`, `findings_wall.md`,
`findings_skill.md`, `analysis/catalogue/README.md`, `analysis/ratios/findings_ratios.md`, `analysis/oor/`, `analysis/dipviz/`.

## References and data credits

- Tyrie, C. J. (2026). What can public 3D scans of ancient stone vessels measure? Scanner limits, artefacts and tests. Preprint, part 1 of 3. Zenodo. [doi:10.5281/zenodo.25420446](https://doi.org/10.5281/zenodo.25420446)
- Tyrie, C. J. (2026). A shape comparison of excavated Egyptian predynastic jars (Petrie Museum) and privately held "UnchartedX" stone vases. Preprint, part 3 of 3. Zenodo. [doi:10.5281/zenodo.25420457](https://doi.org/10.5281/zenodo.25420457)

**Data (licence requires attribution):**
- ScanCivilization (2026). Petrie-0525: 3D scans of ancient Egyptian stone vessels from the Petrie Museum
  (Keyence VL-500). Zenodo. https://doi.org/10.5281/zenodo.24487860. CC BY 4.0.
- ScanCivilization (2026). Petrie-1225: 3D scans of ancient Egyptian vessels from the Petrie Museum (Revopoint
  MetroX). Zenodo. https://doi.org/10.5281/zenodo.24487867. CC BY 4.0.
- Objects: Petrie Museum of Egyptian and Sudanese Archaeology, UCL. Licence text:
  https://creativecommons.org/licenses/by/4.0/.
  Objects identified by UC number. Catalogue: UCL Collections Online, https://collections.ucl.ac.uk/.
  We cut, re-aligned, simplified (UC7707, UC41211) and measured these meshes; no scan data is redistributed here.
- "UnchartedX" vase scans (Vase, Vase-1, -2, -3, -5): made public through UnchartedX (Ben van Kerkwyk),
  https://www.youtube.com/@UnchartedX. Downloaded from the UnchartedX website (since replaced there by watermarked
  copies). Owners and scanning operators as in the naming note (see the naming note in the master write-up, section 2).
  Offered open for research use when downloaded; not redistributed with this work.
- ScanCivilization (2026). Maximus Energy: 3D scans of ancient Egyptian stone vessels (ME1 to ME8). Zenodo.
  https://doi.org/10.5281/zenodo.24487877. CC BY 4.0.

**Publications and reports:**
- Fomitchev-Zamilov, M. (2025). A metrological method for manufacturing quality assessment and classification of
  ancient Egyptian stone vessels. *npj Heritage Science*. https://doi.org/10.1038/s40494-025-02196-7
- Zhang, Z. (2026). Form error scales with size in predynastic Egyptian stone vessels but not in lathe-turned
  vessels (v2, with preregistered tests). Zenodo. https://doi.org/10.5281/zenodo.24777603; related results
  https://doi.org/10.5281/zenodo.24437154, https://doi.org/10.5281/zenodo.24774327,
  https://doi.org/10.5281/zenodo.24855818
- ArcSci (2025). PV001 analysis report, v01.20. https://arcsci.org/pdf/PV001_v01.20.pdf; catalogue
  https://arcsci.org/catalogue.html
- Qvist, M. (2023). Initial geometric analysis of the pre-dynastic vase.
  https://unsigned.io/log/2023_02_24_Initial_Geometric_Analysis_of_the_Pre_Dynastic_Vase.html
- McWut-src, AncientAnomalies (GitHub repository). https://github.com/McWut-src/AncientAnomalies

**Software:**
- trimesh, NumPy, SciPy, shapely, zstandard, fast_simplification.
- vld2-reader 0.1.0 (ours), https://pypi.org/project/vld2-reader/, for the native Keyence .vld2 files.
- Analysis code, saved results and notes: C. J. Tyrie (2026), *stone-vessel-metrology*, Verax Antiquity, https://github.com/verax-antiquity/stone-vessel-metrology (MIT licence).
  Paths in `code font` below refer to that repository.

Version 2: title and abstract narrowed ("vertical working", not "not lathed"); new fakes for lathe blanks
finished by vertical passes and for oval lathes (4.2a); Keyence and Revopoint reported separately; denominators
explained; oval, V1 to V4, steadiness and half-jar score defined; Zhang's measure distinguished; claims about bores,
tool marks and UC41211 qualified.
