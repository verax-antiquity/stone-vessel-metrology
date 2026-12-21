# A shape comparison of excavated Egyptian predynastic jars (Petrie Museum) and privately held "UnchartedX" stone vases

*C. J. Tyrie, Verax Antiquity. ORCID [0009-0003-9218-1573](https://orcid.org/0009-0003-9218-1573)*

*Preprint, version 4 (draft), December 2026. Version 3: Part 3 of 3; cites papers 1 and 2. [doi:10.5281/zenodo.25487635](https://doi.org/10.5281/zenodo.25487635) (all versions: [10.5281/zenodo.25420457](https://doi.org/10.5281/zenodo.25420457))*

> **Naming note.** "UnchartedX" is used here only as a label for the set of scans made public through Ben van Kerkwyk's UnchartedX channel. UnchartedX presented them, but did not scan them. Reported (not confirmed by us): the vases are privately owned, several from Adam Young's collection (Artifact Foundation). The 2023 granite vase was scanned by outside metrology specialists with a GOM ATOS structured-light scanner. We have not confirmed who scanned each vase, or with which scanner.

## Abstract
- We measured five privately held stone vases whose scans were made public through UnchartedX (Vase, Vase-1, -2, -3,
  -5), excavated Egyptian predynastic jars from the Petrie Museum, and vessels of known method, all on one set of
  measures from each scan's out-of-round grid.
- The UnchartedX vases are 11 to 38 µm oval (median 14) and 15 to 44 µm out of round (rms, median 33). Most of that
  is near or below what these scans can resolve (differences under about 40 µm are not significant, paper 1), so the
  values are upper limits, not measured roundness. Where the inside was captured (3 vases), the bore centre is within
  about 0.02 to 0.16 mm of the outside axis; below 0.1 mm that is also an upper limit.
- The 18 measurable Keyence Petrie jars are 95 to 1134 µm oval (median 375) and 104 to 773 µm out of round (median
  307): about 27 times the UnchartedX median for oval, 9 times for out-of-round and 4 times for lumpiness. Their
  bores are 0.24 to 1.7 mm off the outside axis, with a steady thin side (paper 2).
- Both groups have smooth outlines; we did not compare outline smoothness on one measure.
- None of the UnchartedX vases exceeds 40 µm oval, so none carries paper 2's handle-based working signs, which are
  only scored above that. Their shape is consistent with fixed-axis turning and fine finishing; this is an
  inference, not a test against other methods.
- Against ScanCivilization's Modern Reference set, the UnchartedX median oval (14 µm) is close to modern replicas
  (14 µm, n = 4) and good machined vessels (median 31 µm, best 6 µm), and far from modern handmade vessels (188 µm).
  The ranges overlap and the groups are small; no significance test is made.
- The groups differ in find history and selection, so the scans cannot say whether the difference is one of date,
  workshop, method, restoration or modern manufacture.

## 1. Question
Do the privately held vases and the excavated jars come from the same making tradition, judged only by shape?

## 2. Material
- **UnchartedX / private:** Vase (= ArcSci PV001, also CT-scanned), Vase-1, -2, -3, -5. No excavation record,
  selected as perfect pieces.
- **Petrie predynastic jars:** 20 on the Keyence (Petrie-0525), with excavation records (paper 2); 18 measurable
  (UC4649 and UC15585 fail the axis fit). The 9 later Revopoint pieces (Petrie-1225) are listed separately and are not
  predynastic.
- **Modern Reference (Keyence):** machined, handmade and replica vessels of known method; 27, 26 and 4 measurable
  objects in this run (axis-fit failures M3, M5, M23-base, R3, R4 and flat plates excluded; repeat scans of one
  object counted once).
- **Scanners:** the UnchartedX scans were made with scanners we cannot confirm (one reported as a GOM ATOS), without
  native project files or repeat captures. The Petrie and Modern Reference scans are Keyence or Revopoint (paper 1).
  The oval and out-of-round floors in paper 1 come from the Keyence and Revopoint, not from the UnchartedX scanners.
- **Others:** the npj 2025 set (ME1 to ME8) and ArcSci replicas (RV1 to RV3), for context.

## 3. Results

### Definitions (all measures, this paper)
| Measure | Definition |
|---|---|
| Out-of-round grid | outer radius at 1440 angles in each 1 mm slice, about the fitted axis, handles left out |
| Oval | in each slice, amplitude of the 2-per-turn Fourier term (half its peak-to-peak); median over slices at 10 to 90% of height; per object, median over its scans |
| Out-of-round | in each slice, rms radius after removing the mean and the 1-per-turn (centring) term, so it includes the oval and all finer terms; median over slices as above |
| Lumpiness | as out-of-round, after also removing the 2-per-turn term |
| Bore offset | median distance between the centre of the inside and the outside axis over slices with the inside captured (UnchartedX); for Petrie, the 1-per-turn wall-thickness variation from wall maps (paper 2) |
| Working signs V1 to V4 | as defined in paper 2; V2 to V4 are only scored when V1 (oval over 40 µm) holds |
| Paper 4's out-of-round | peak-to-peak after a 5-step median filter, so its values (51 to 146 µm) are about 2 to 4 times the rms values here |

All values come from `analysis/paper3v3/measures.py` (`measures.txt`). Vase-2 and Vase-3 use the re-framed grids
of paper 1 version 2.

### 3.1 Different roundness
| Median per object [range], µm | UnchartedX (5) | Petrie, Keyence (18) | ratio of medians |
|---|---|---|---|
| Oval | 14 [11 to 38] | 375 [95 to 1134] | 27 |
| Out-of-round (rms) | 33 [15 to 44] | 307 [104 to 773] | 9 |
| Lumpiness | 25 | 92 | 4 |
| Bore offset | 0.02 to 0.16 mm (3 vases) | 0.24 to 1.7 mm (8 jars, wall maps) | |
| Thin side steady up the jar | no (Vase, Vase-5) | yes in 6 of 8 | |
| Working signs (paper 2) | not scored: V1 fails on all 5 | V3 strong on 3 | |

Per vase (oval / out-of-round / lumpiness, µm): Vase 11 / 15 / 13; Vase-1 38 / 44 / 34; Vase-2 26 / 33 / 25;
Vase-3 13 / 40 / 39; Vase-5 14 / 21 / 18. The later Revopoint Petrie pieces measure 206 / 167 / 90 (medians, n = 9).

### 3.2 What the UnchartedX scans can and can't say
- Their numbers are upper limits. True roundness is somewhere between perfect and these values.
- The scanners are unconfirmed and there are no repeat captures, so the Keyence floor of paper 1 is only a guide.
- **Vase-2 and Vase-3.** Their first grids came from failed axis fits and looked 0.5 to 1 mm out of round. Re-framed
  (Vase-2 on its own refined axis; Vase-3 with the about 2° tilt found by a tilt search), they measure as in the
  table. An earlier draft of paper 4 called them rough on the failed grids; that claim is withdrawn.
- **Bore offsets.** The inside was captured on Vase, Vase-1 and Vase-5 (0.02, 0.16 and 0.06 mm). On fully covered
  slices only, Vase-5 gives 0.45 mm, so its value is uncertain. Fake bores were tested from 0.1 mm up (paper 1), so
  smaller values are upper limits.
- **Vase-1 carries seven decorative concentric ribs** (pitch about 18 mm, height 0.9 to 1.9 mm), even radially to
  33 to 76 µm all round. But all the ribs and the rim lie in parallel planes tilted about 0.45° to the body's own
  axis, and the ribs wander 0.2 to 0.5 mm up and down. A single lathe chucking would make them square to the body.
  So the ribs and rim were most likely cut in a separate set-up from the body, though re-chucking, lapping or later
  rework would also do it (`analysis/vase1/README.md`).

### 3.3 Comparison with others' findings
- **npj 2025:** Petrie outsides are poor in circularity, and insides rounder but off-centre. This agrees with us.
- **ArcSci PV001 CT:** high precision (surface RMSD 22 µm, better than every vessel in their set, CNC-made ones
  included). This agrees with our Vase scan. ArcSci (2025) now judge PV001 most likely modern or reworked, and
  allege that data supplied by the collection's owner were misused or substituted. We cannot test that claim. Our
  Vase scan and their CT agree in shape, but if the allegation is right, agreement alone does not prove the two
  datasets show the same object in the same state.
- **Qvist's radius ladder:** Qvist (2023) proposed that PV001's circles follow radii R(n) = (√6/2)ⁿ. ArcSci (2025)
  refuted this, and Qvist accepted the refutation in a 2025 preface. He now states PV001 is "definitely not
  5,000 years old" (modern, or ancient but reworked). Independently, our fitted arc radii show no √6/2 ladder on
  any of the 17 vessels with arc fits, PV001 included (`analysis/analog/ladder_test.txt`). ArcSci also confirm several π and φ²
  ratios on PV001 to 0.05 to 0.2%. Our ratio test on 42 jars (all scans with a usable outline, both museums) finds no π or φ beyond chance across the population; one
  very precise object and a population test can both be right.

### 3.4 Against vessels of known method (`analysis/paper3v3/measures.txt`)
| Median per object [range], µm | n | oval | out-of-round | lumpiness |
|---|---|---|---|---|
| UnchartedX | 5 | 14 [11 to 38] | 33 [15 to 44] | 25 |
| Modern replicas | 4 | 14 [9 to 34] | 23 [17 to 36] | 21 |
| Modern machined | 27 | 31 [6 to 205] | 33 [6 to 169] | 21 |
| Modern handmade | 26 | 188 [59 to 1031] | 196 [84 to 771] | 130 |
| Petrie, Keyence | 18 | 375 [95 to 1134] | 307 [104 to 773] | 92 |
| Petrie, Revopoint (later) | 9 | 206 [68 to 797] | 167 [106 to 565] | 90 |

- The UnchartedX medians are close to the modern replicas and the better machined vessels, and far from modern
  handmade work and the Petrie jars. Machined vessels range widely (6 to 205 µm), so this is closeness to the good
  end of that group, on small numbers.
- ArcSci (2025), Qvist (2025 preface) and Fomitchev-Zamilov (2026) read this as consistent with modern manufacture
  or reworking; UnchartedX disputes it (May 2026).
  Roundness alone cannot date a vessel. What these measurements show is that, in roundness and surface, the
  UnchartedX pieces cannot be told apart from modern machined ones.

### 3.5 A known modern forgery (new in version 4)
Manchester Museum identifies its calcite bowl 11087 as a modern forgery. Scanned on a Revopoint (ScanCivilization,
Manchester deposit), it is a shallow bowl 77 mm across and 32 mm high, too flat for the jar method, so it was
measured with a method for flat objects: rim and inner wall classed by the way their surface faces, and fitted
in height bands as above (`analysis/maceheads/flat_objects.py`, `flat_objects.txt`).

| Calcite bowl 11087 (modern forgery) | µm |
|---|---|
| Rim oval / out-of-round | 130 / 148 |
| Inner wall oval / out-of-round | 34 / 75 |
| Inner wall centre vs rim centre | 160 |

- It is the most precise of the ten flat Manchester objects measured the same way (the bowls and plates are 199 to
  322 µm rim oval), but its rim is about ten times less round than the UnchartedX median (14 µm).
- So a known modern fake is not, by that fact, machine-precise: this forger worked to a handmade-like level. Being
  modern does not explain the UnchartedX precision by itself; a precise modern origin would need precise modern
  methods, as for the machined vessels in 3.4.
- One object, a shallow bowl rather than a jar, on a different scanner with no repeat capture: an illustration, not
  a test.

## 4. Reading
- The UnchartedX vases are consistent with fixed-axis turning and fine finishing (an inference; other methods that
  give the same roundness were not tested). The strongest Petrie jars fit vertical working and a separately cut bore
  (paper 2).
- **The two groups differ in history:** excavated and handled pieces against pieces bought privately and selected
  for perfection. The difference could be:
  - date or workshop;
  - selection (the best pieces surviving, or being chosen by the private collectors);
  - restoration or re-polishing;
  - modern manufacture.

  The scans can't tell these apart.
- What is clear: the precision of the UnchartedX group is **not representative** of the excavated predynastic
  jars measured here.

## 5. Caveats
- Five objects, unconfirmed scanners, no repeat captures, no native files, no find records.
- No confidence intervals or significance tests; medians and ranges are descriptive.
- Petrie condition (burial, chips) adds error. Chips are masked in paper 2 and cover under 3% on the strong jars;
  we have not tested whether damage could make a 1 mm bore offset, though it seems unlikely.
- The UnchartedX roundness is only an upper limit.

## 6. What would settle it
- Repeat scans or CT of the UnchartedX vases.
- Material or tool-mark study (out of scope for shape scans).
- Precise vessels with secure excavation contexts, scanned the same way.

Sources in the code repository: `analysis/paper3v3/`, `analysis/maceheads/`, `analysis/vase1/`, `analysis/vase2/`, `analysis/comparison_npj.md`, `analysis/comparison_ArcSci.md`.

## Version note
Version 2 (Dec 2026): adds ArcSci (2025) and Qvist (2025 preface) on PV001, including the data-substitution
allegation, and our independent check of the √6/2 radius ladder. No result of version 1 changes.
Version 3 (Dec 2026): title made a shape comparison; all groups re-measured on one set of defined measures
(definitions table), with Vase-2 and Vase-3 on re-framed grids; Petrie split by scanner; ratios given per measure;
upper-limit and small-sample caveats added; inferences labelled; a withdrawn claim of paper 4's earlier draft noted.
Version 4 (draft, Dec 2026): adds the Manchester Museum's known modern forgery, calcite bowl 11087 (3.5).

## References and data credits

- ArcSci (2025). Revisiting old findings. https://arcsci.org/articles/revisiting_old_findings.html
- Qvist, M. (2023, preface added 16 Sep 2025). Abstractions set in granite. https://unsigned.io/granite-artefact/

- Tyrie, C. J. (2026). What can public 3D scans of ancient stone vessels measure? Scanner limits, artefacts and tests. Preprint, part 1 of 3. Zenodo. [doi:10.5281/zenodo.25420446](https://doi.org/10.5281/zenodo.25420446)
- Tyrie, C. J. (2026). Vertical working on Egyptian predynastic stone jars: shape evidence from 3D scans of the Petrie Museum collection. Preprint, part 2 of 3. Zenodo. [doi:10.5281/zenodo.25420454](https://doi.org/10.5281/zenodo.25420454)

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
- ScanCivilization (2026). Manchester: 3D scans of objects and vessels from Manchester Museum (Revopoint MetroX).
  Zenodo. https://doi.org/10.5281/zenodo.24487873. CC BY 4.0. Objects: Manchester Museum, The University of
  Manchester; 11087 identified by the museum as a modern forgery.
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
