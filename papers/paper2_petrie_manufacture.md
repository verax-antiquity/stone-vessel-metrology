# Worked vertically, not lathed: shape evidence from 3D scans of Petrie Museum predynastic stone jars

*C. J. Tyrie, Verax Antiquity. ORCID [0009-0003-9218-1573](https://orcid.org/0009-0003-9218-1573)*

*Preprint, version 1, December 2026. Part 2 of 3; cites paper 1 for scanner limits. [doi:10.5281/zenodo.25420455](https://doi.org/10.5281/zenodo.25420455)*

## Abstract
Two earlier studies of the same Petrie scans found that the jar outsides were not lathe-turned (Fomitchev-Zamilov 2025).
Zhang (2026) found that their form error matches modern handmade vessels and grows with size, unlike lathe work (Zhang 2026).
Both point to hand-guided abrasion, but neither could say how the hand work was done, and a direct test for traces
of rotation failed validation (Zhang 2026, H4/H5). We ask that next question.
We analysed 3D scans of 20 predynastic (mostly Naqada II) stone jars and 10 later pieces from the Petrie Museum.
- The outsides are 70 to 900 µm oval (median 285), far above the scanner limit of 2 to 8 µm. That matches modern
  handmade vessels (median 180) and is well above machined ones (median 37), though some machined pieces reach 200 µm.
- Bores were drilled on their own straight axis, offset 0.24 to 1.7 mm from the outside, with the thin side at
  the same angle all the way up.
- We built fake jars (lathe, random hand abrasion, vertical passes) on each real jar's own scan geometry. They
  show that most proposed "signs" of method are weak. Only one, an oval that follows the bulge of the body,
  separates vertical working from random hand work. It is also absent from every real modern handmade and
  machined vessel we scored (0 of 18 and 0 of 8), so it holds on vessels of known method too.
- Three jars carry it strongly (UC5408A, UC15607, UC14996). It matches broad vertical passes up the flanks beside
  the handles, with the jar turned 180° between them.
- A Revopoint bowl, UC41211, has an outside 720 to 860 µm oval around an interior round to about 50 µm.
- Everything observed is within reach of a template, hand or bow rotation, abrasive and a drill.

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

## 2. Material
- Petrie-0525 (Keyence): 20 jars. Petrie-1225 (Revopoint): 10 pieces.
- Known-method controls: ScanCivilization Modern Reference, 30 machined, 27 handmade and 6 replica vessels
  (Keyence), the same set used by Fomitchev-Zamilov (2025) and Zhang (2026).
- Catalogue (UCL Collections Online):
  - stone: basalt 15, diorite 2, andesite porphyry 1, porphyry 1;
  - period: almost all Naqada II;
  - find spots: Naqada tombs incl. T16, T20, B99, 100, 1207, 1782;
  - condition: rims damaged on 9.
- Scanner limits and test rules follow paper 1.

## 3. Methods
- Out-of-round grids; oval, off-centre and handle-dip components; wall-thickness maps; repeat-capture checks.
- Four signs scored per jar:
  - V1: oval above the floor;
  - V2: oval locked to the handles;
  - V3: oval follows the bulge, with zero near the waist;
  - V4: flank dip.
- **Fake jars on each real jar's grid** (40 per kind), with the scan's real gaps and scanner-like bow, oval and noise:
  - LATHE (round);
  - HAND (random abrasion);
  - VERT (flank passes).

  Stress tests used weak passes, 3 times larger random work, a lathe jar held oval, and 10 to 40% missing data.
- Half-jar test: fit the pass geometry on one handle's half, then score it on the unseen half.

## 4. Results

### 4.1 Not lathed
- Every Petrie jar is out of round well above the scanner limit (V1 on all).

### 4.1.1 Check on vessels of known method (ScanCivilization Modern Reference; `analysis/modref/findings_modref.md`)
| | Machined | Modern handmade | Petrie |
|---|---|---|---|
| oval, median per object | 37 µm (6 to 200) | 180 µm (58 to 500) | 285 µm (68 to 900) |
| V1 oval > 40 µm | 13/29 | 27/27 | 30/30 |
| V2 oval along handles | 3/8 | 11/18 | weak |
| **V3 oval follows the bulge** | **0/8** | **0/18** | **7/30** |
| V4 flank dip | 1/8 | 3/18 | |

- **V3 holds on real vessels.** No modern handmade or machined vessel shows it in the handle-based scoring.
- **V1 alone does not rule out a machine.** Real machined vessels can be 50 to 200 µm oval, which our ideal lathe
  fakes did not allow. These ovals are real shape, not scanner or method error: the same pipeline gives 6 to 7 µm on
  the best machined vessels, and the ovals have random scanner directions, don't grow with size, and repeat across
  captures. They keep one size and direction up the whole vessel, as clamping or fixturing would, which is why V3
  stays at zero on them.
- V2 is as common on modern handmade (61%) as chance predicts, as the fakes showed.
- Lathe-plus-scanner fakes never score on any sign.
- Bores sit on their own axis. Wall maps show a 0.24 to 1.7 mm offset, with the thin side steady (0.99 to 1.00) up the jar.
  Fakes confirm the method recovers 0.1 to 1 mm offsets exactly.
- Insides are rounder (28 to 91 µm) than outsides (110 to 370 µm).

### 4.2 Which signs discriminate
| Sign | Lathe fakes | Random hand fakes | Vertical fakes |
|---|---|---|---|
| V2 oval locked to handles | 0% | 52 to 72% | 100% |
| V3 oval follows bulge | 0% | 0 to 7% | 90 to 100% |
| V4 flank dip | 0% | 35 to 50% | 100% |

Only V3 discriminates. It survives every stress test, and a lathe jar held oval never shows it.

### 4.3 Three vertically worked jars
- **UC5408A, UC15607, UC14996** carry V3 (r 0.97 on the first two).
- UC5408A and UC15607:
  - oval 550 to 680 µm, narrow along the handle line, repeating between captures to 5 to 10% and 1 to 4°;
  - a broad sunken band up each flank beside each handle, deepest at the belly (1.2 to 1.6 mm at peak), one side
    1.5 to 4 times deeper, the same turning side at both handles;
  - the rest of the surface smooth, with local lumps of 37 µm.
- **Best-fitting action:** a pass 150 to 220° wide, centred 20° off each handle, pressed hardest at the bulge,
  running the full body height. The jar was turned 180° between the two handles.
- **Half-jar test:** a fit on one half predicts the other half (scores 1 to 3, against 50 to 70 for random work).
  It works moderately on UC4356 and fails on UC6226.
- **Not wear, damage or processing:** texture matches elsewhere, and chips cover under 3%. The oval is present in
  the raw scanner views (paper 1).

### 4.4 The other jars
- Most jars have an oval and flank dips that random hand abrasion also produces.
- They are not lathed (4.1), but they don't show vertical working either.
- The honest summary:
  - three clearly vertically worked;
  - most undetermined;
  - none lathe-turned.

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
- Fixed-axis lathe.
- Indexed milling into a polygon: the stop pattern would show, and doesn't.
- Rigid full-height passes at many stops: real errors fade within 1 to 3 cm.
- Rolling or centreless rounding: no odd-lobe pattern.

## 5. Reading
1. The outline was controlled tightly (fair to 3 to 47 µm) by a template or guide.
2. The body was worked by hand-guided passes, not turned. On the best jars, broad vertical passes beside the
   handles came at two positions 180° apart.
3. The bore was drilled separately on its own straight axis, and is the most accurate part.
4. The surface was finished by hand abrasion. There are no tool marks or stop pattern.

All of this is within reach of a template, hand or bow rotation, abrasive sand and a tube or boring drill.

## 6. Caveats
- Only three strong cases.
- The vertical fakes use our own pass model. V3 rules out the alternatives we tested, not every conceivable one.
- There is no modern handled control scanned on the Keyence.
- UC41211 is unconfirmed without its native Revopoint project.

## 7. What would settle it
- Modern jars made by known methods (lathe vs vertical), scanned on the same scanners.
- The npj machined and handmade sets, and ArcSci's CNC vessels.

Sources in the code repository: `analysis/machine/findings_vertical.md`, `findings_checks.md`, `findings_bores.md`, `findings_wall.md`,
`findings_skill.md`, `analysis/catalogue/README.md`, `analysis/ratios/findings_ratios.md`, `analysis/oor/`, `analysis/dipviz/`.

## References and data credits

- Tyrie, C. J. (2026). What can public 3D scans of ancient stone vessels measure? Scanner limits, artefacts and tests. Preprint, part 1 of 3. Zenodo. [doi:10.5281/zenodo.25420447](https://doi.org/10.5281/zenodo.25420447)
- Tyrie, C. J. (2026). Two populations of stone vessels? Excavated Petrie jars against privately held "UnchartedX" vases. Preprint, part 3 of 3. Zenodo. [doi:10.5281/zenodo.25420458](https://doi.org/10.5281/zenodo.25420458)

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
