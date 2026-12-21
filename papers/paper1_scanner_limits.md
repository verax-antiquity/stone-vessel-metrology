# What can public 3D scans of ancient stone vessels measure? Scanner limits, artefacts and tests

*C. J. Tyrie, Verax Antiquity. ORCID [0009-0003-9218-1573](https://orcid.org/0009-0003-9218-1573)*

*Preprint, version 2, December 2026. Part 1 of 3. [doi:10.5281/zenodo.25487633](https://doi.org/10.5281/zenodo.25487633) (all versions: [10.5281/zenodo.25420446](https://doi.org/10.5281/zenodo.25420446))*

## Abstract
Public structured-light scans of Egyptian stone vessels (Petrie Museum UCL on Keyence VL-500 and Revopoint
MetroX; privately owned vases; the npj 2025 set) are being used to argue about manufacturing precision. We
measure what these scans can resolve:
- Reference balls come out 3 to 8 µm oval on the Keyence (12.7 mm balls) and 2.4 to 7.4 µm on the Revopoint (25.4 mm ball). This checks the oval term only.
- Between independent Keyence captures, oval size repeats to 10 to 30 µm and broad features such as the handle dip to 1 to 20 µm; whole-jar radius agrees only to 35 to 97 µm rms, and 5 to 10 mm hills and hollows only partly repeat.
- Using the native Keyence project files, we show that out-of-round shape is already present in each raw
  turntable view, so it is not made by stitching.
- An apparent bent axis is a single-view scanner effect: it is present in raw views, is no larger than a
  synthetic copy's, and its direction does not repeat between captures (four pairs).
- Several features we first took as real are artefacts: fine "tool marks", chisel-like patches, axis drift,
  bends and mirror symmetry.

We give practical limits and a test sequence for anyone analysing these data.

## 1. Data
| Set | Scanner | Objects | Repeats | Native files |
|---|---|---|---|---|
| Petrie-0525 | Keyence VL-500 | 20 Egyptian predynastic jars, reference balls, 32 mm stand | 11 objects captured twice | part 3 (5 objects) |
| Petrie-1225 | Revopoint MetroX | 10 pieces, 25.4 mm reference ball | none | not used |
| "UnchartedX" set (private owners; scanned by third parties) | structured light, reportedly GOM ATOS (about 20 µm class) | 5 vases | Vase-5 two processings | no |
| npj 2025 (Maximus Energy) | not stated | ME1 to ME8 | | no |

> **Naming note.** "UnchartedX" is used here only as a label for the set of scans made public through Ben van Kerkwyk's UnchartedX channel. UnchartedX presented them, but did not scan them. Reported (not confirmed by us): the vases are privately owned, several from Adam Young's collection (Artifact Foundation). The 2023 granite vase was scanned by outside metrology specialists with a GOM ATOS structured-light scanner. We have not confirmed who scanned each vase, or with which scanner.

## 2. Methods
- Axis fit, centre-line refinement, out-of-round grid (angle × height), Fourier split per slice.
- Repeat-capture comparison after rotation matching.
- Perfect synthetic copies with each scan's real gaps and noise, to measure the method's own floor.
- Reference-ball and stand fits.
- Native Keyence .vld2 project files: raw depth views, camera model and turntable transforms. Each raw view is
  registered to the fused mesh at sub-pixel level, and the raw-minus-fused residual is pooled round the object.

**Definitions.** Each scan is aligned to a fitted axis and cut into horizontal slices (handles left out). In each slice the outer radius is sampled at 1440 angles and split into Fourier terms. *Oval* is the amplitude of the 2-per-turn term (half its peak-to-peak), after removing the off-centre (1-per-turn) term; the per-vessel value is the median over slices, with chipped or damaged points masked where stated. *Out-of-round* is the peak-to-peak radius after removing the off-centre term only. *Whole-jar radius rms* is the rms difference of two aligned captures over all slices and angles after rotation matching. *Centre-line wander* is the peak-to-peak distance of the slice centres from a straight fitted axis. Repeat ranges are the range over the 11 repeat pairs (4 for the axis). Synthetic copies are perfect surfaces of revolution with each scan's own holes and scanner-like noise added (`analysis/findings_scanner_error.md`).

## 3. Results

### 3.1 Reference objects
- Keyence 12.7 mm balls: oval 3 to 8 µm. The 32 mm turned stand the ball sits on (a second, larger reference): 1 to 14 µm.
- Revopoint 25.4 mm ball: oval 2.4 to 7.4 µm, shape rms 0.8 µm.
- No larger reference object exists in these sets. If the scanner's oval grew with size squared from about 7.5 µm at 25 mm, it would be about 45 µm at 60 mm and 140 µm at 107 mm. The stand (2.5× the ball) shows no such growth, and the Petrie jars at those sizes measure 52 to 616 µm, 3 to 7 times more than even this worst case (`analysis/damage/findings_scale.md`).

### 3.2 Repeat captures (Keyence)
- Whole-jar radius agrees to 35 to 97 µm rms.
- Oval size agrees to about 10 to 30 µm, direction to 1 to 4°.
- Broad features such as the handle dip agree to 1 to 20 µm.
- 5 to 10 mm hills and hollows only partly repeat: about half or more doesn't.
- Fine ripple (6 to 45° periods, 10 to 60 µm) does not repeat. Its roughly 30° period matches the view steps.

### 3.3 Native files: what processing does and doesn't add
- The native mesh equals the published mesh.
- Turntable registration misfit (4 to 317 µm per step) does not change the measured oval.
- Raw views differ from the fused mesh by only 3 to 21 µm in the oval term, against real ovals of 131 to 637 µm.
- Status flags (interpolated or poor data) are not concentrated in any shape feature.

### 3.4 The bent axis is a scanner effect
- The centre line wanders 20 to 70 µm on Keyence jars, against a 0 to 46 µm method floor.
- The bow's direction does not repeat between captures: the four repeat pairs give direction matches (cosine of the angle between bows) of +0.16, -0.25, -0.90 and +0.22, where +1 would be the same direction. Four pairs is a small sample.
- The raw views carry the same bow as the fused mesh (difference 4 to 38 µm), so stitching didn't make it.
- **Conclusion:** the measured wander (20 to 70 µm) is no more than 1.5 times the synthetic floor and does not repeat, so on these scans a bend smaller than about 70 µm (the largest seen) cannot be told from the scanner's own.

### 3.5 Things that looked real and weren't
- **Fine "tool marks" and chisel-like patches:** rendering and noise. They don't repeat.
- **Axis drift of 1 to 4 mm** on UnchartedX vases: a tilted-axis fitting error. Owners' dial-gauge checks of the real vases were reported to show no wobble (secondary report; we have no gauge data).
- **Bends:** see 3.4.
- **Mirror symmetry in a residual map:** came from rotation matching that allowed a flip.
- **Large ovals on Vase-2 and Vase-3** (312 to 1375 µm): failures of the standard axis set-up on these squat vases. Measured in a correct frame (Vase-2 in its own aligned scan frame; Vase-3 with the bowl set-up, which tilts the axis about 2° from the scan frame), the ovals are 18 to 48 µm (median 26) and 9 µm, with damaged points masked. Without the tilt (axis refined from the scan frame only) Vase-3 gives 25 µm, so its value depends on the axis to about 15 µm. The bowl-set-up grids were filed as "Vase-2B" and "Vase-3B"; they are the same scans, not second captures, and the Vase-2 tilt search failed (15°). Any grid made with the failed axis, including later re-uses of it, should not be used for these two vases.

### 3.6 Method checks
- Fake bores with known offsets of 0.1, 0.25, 0.5 and 1 mm are recovered to within 3 µm by the wall-thickness method (`analysis/machine/fake_bore.txt`).
- An outside oval does not leak into the offset.
- Very large meshes can be shrunk (33 M to 2 M triangles) and stay within 0.5 to 1.6 µm median.

### 3.7 Known-method vessels and scanning spray (`analysis/modref/findings_modref.md`)
- The best machined vessels measure 6 to 15 µm oval at full jar size (M18, M32, M33, M34, M7). That is an upper
  limit for scanner error plus machining error on the Keyence, and it agrees with the reference balls.
- Scanning spray makes little difference: M1 is 41 µm sprayed and 33 µm unsprayed, M2 is 20 µm and 19 to 24 µm,
  and M2's optical capture is 14 µm.

## 4. Practical limits (summary table)
| Quantity | Trust above | Notes |
|---|---|---|
| Oval: scanner error at jar size | up to 6 to 15 µm | best machined vessels and reference balls (3.1, 3.7) |
| Oval, off-centre, handle-locked shape: a real difference between captures or vessels | about 40 µm | single-capture oval sizes repeat to 10 to 30 µm, so smaller differences are not significant |
| Local 5 to 10 mm lumps | about 100 µm | half doesn't repeat |
| Fine marks, ripple (6 to 45° periods) | not usable | up to at least 60 µm, view-step artefacts |
| Axis straightness | not usable below about 70 µm | largest wander seen; no more than the synthetic floor |
| Bore offset (wall map) | about 0.1 mm | validated on fakes |

## 5. Recommended test sequence
1. Fit the axis, then check it on a perfect copy with the same gaps.
2. Require every feature to repeat on a second capture, or at least to stand above the gap-matched copy.
3. Check against the reference ball scaled to object size.
4. Where native files exist, test the feature in the raw views.
5. Treat anything below the limits in section 4 as unmeasured.

## 6. Caveats
- Only part 3 of the native Keyence files (5 objects) was examined; they were the ones available, not a chosen subset.
- Ranges are given without confidence intervals; with 11 repeat pairs (4 for the axis) they are indications, not tight limits.
- No jar-size calibrated artefact (such as a CMM-measured cylinder) was scanned; the jar-size floor rests on the stand, the machined vessels and the worst-case scaling.
- There are no Revopoint repeat captures.
- Who scanned each "UnchartedX" vase, and with which scanner, is only known from secondary reports.

Sources in the code repository: `analysis/findings_scanner_error.md`, `analysis/native/`, `analysis/findings_bends.md`, `analysis/damage/sphere_oval*.txt`,
`analysis/machine/fake_bore*`, `analysis/machine/dec_check.py`.

## References and data credits

- Tyrie, C. J. (2026). Vertical working on Egyptian predynastic stone jars: shape evidence from 3D scans of the Petrie Museum collection. Preprint, part 2 of 3. Zenodo. [doi:10.5281/zenodo.25420454](https://doi.org/10.5281/zenodo.25420454)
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

## Version note
Version 2: abstract made measure-specific (reference balls by scanner; oval, broad-feature and whole-radius repeatability separately); definitions added; worst-case size scaling given in numbers; axis bound explained; dial-gauge report marked as secondary; fake-bore recovery quantified; summary table split into scanner error and significant difference for the oval; caveats on sample size and calibration added; failed-axis grids for Vase-2 and Vase-3 flagged. Prompted by an outside review.
