# Petrie scans: catalogue details and download list (19 Dec 2026)

Catalogue fields scraped from the UCL Collections Online records linked in the Petrie-0525 object index
(`ucl_catalogue_0525.json`). Group = our first-look workmanship group (analysis/machine/findings_skill.md).

| Jar | Stone | Period | Size | Tomb / note | Group |
|---|---|---|---|---|---|
| UC14996 | basalt | Early Dynastic Period | height: 8 cms |  | tight |
| UC15581 | basalt | Naqada II | width: 15 cms | rim/edge damaged | rough |
| UC15585 | basalt | Naqada II | width: 15.5 cms | rim/edge damaged | axis fit failed |
| UC15603 | basalt | Naqada II | height: 8 cms |  | tight |
| UC15604 | andesite | ~Naqada II | height: 6.1 cms | rim/edge chipped | tight |
| UC15606 | basalt | Naqada II | height: 6.1 cms | rim/edge chipped | tight |
| UC15607 | basalt | Naqada II | height: 7.2 cms | rim/edge ground away | big clean oval |
| UC15626 | basalt | Naqada II | height: 8.4 cms | rim/edge chipped | between |
| UC15629 | basalt | Naqada II | height: 6.4 cms |  | tight |
| UC15655 | basalt | ~Naqada I | height: 14.3 cms |  | large |
| UC15658 | basalt | ~Naqada II | height: 10 cms | tomb 1868 | rough |
| UC15719 | basalt | ~Naqada II | height: 10.7 cms |  | axis fit failed |
| UC4354 | diorite | Naqada II | height: 7.7 cms | Tomb T 16 | tight |
| UC4356 | basalt | Naqada II | height: 15.2 cms | Tomb T 16 | large |
| UC4649 | diorite | Naqada III | diameter: 4.1 cms | Cemetery T Tomb 20; rim/edge broken | not yet run |
| UC4978 | porphyry | Naqada Period | height: 13.5 cms | Cemetery B Tomb 99; rim/edge damaged | large |
| UC5408A | basalt | Naqada II | height: 2.7 ins | Tomb 100 | big clean oval |
| UC5607 | basalt | Naqada II | ? | Tomb 1782; rim/edge chipped | rough |
| UC6192 | ? | ? | ? |  | tight |
| UC6226 | basalt | ~Naqada II | ? | Tomb 1207 | rough |

## Download / to-do list

**Petrie-0525 (Keyence):** we already have every object in the index. To do on our side: run UC4649 (diorite,
Naqada III, handle broken) through the pipeline. UC6192 has no catalogue link in the index.

**Petrie-1225 (Revopoint):** catalogue links are not in our index. Scans we have: UC6347, UC41381, UC15682, UC26282,
UC6190, UC18648, UC19201. **Not downloaded: UC7707, UC7708, UC41211.** Please grab those if they are public.

**Native Keyence files:** we have part 3 only. The other parts would let us repeat the raw-view checks on more jars.

## What the catalogue already shows
- Stones: basalt 15, diorite 2 (UC4354, UC4649), andesite porphyry 1 (UC15604), porphyry 1 (UC4978).
- Period: almost all Naqada II. UC15655 is ~Naqada I, UC4649 Naqada III, UC14996 Early Dynastic.
- Same tomb: **UC4354 and UC4356 both come from Naqada Tomb T16**. A diorite "tight" jar and a basalt "large" jar from one
  burial, so workmanship differs within a single grave group.
- The two "big clean oval" jars are both basalt barrel vases with horizontally perforated lugs (UC5408A, Tomb 100; UC15607,
  no tomb).
- The 0525 set is basalt-heavy, so stone can't be separated from workmanship yet. More non-basalt jars would help.

## UC4649 run (19 Dec 2026)
- The standard pipeline fails: oval 5-7 mm, 15 mm of usable height. The axis fit is thrown by the squat shape
  (72 x 74 x 32 mm) and the broken handle.
- Direct fit (`analysis/machine/uc4649_direct.py/.txt`: PCA axis, robust circle per slice) over the body
  (h -7 to +3 mm):
  - R 33-36 mm;
  - **oval 350-420 um**;
  - local rms 130-220 um.
- Shoulder and rim slices are broken or chipped and not usable.
- That puts it with the "large / rough" jars, not the tight group. No handle-lock or bulge test was possible.
- The catalogue's "diameter 4.1 cm" is probably the mouth; the body is about 71 mm across.

## New Petrie-1225 scans (19 Dec 2026): UC7707, UC7708, UC41211
- Downloaded by the user. The Publish meshes were used. UC7707 (11.8 M triangles) and UC41211 (33.3 M) were
  shrunk to 2.1 M and 2.3 M triangles (`analysis/machine/stl_cluster.py`, fast_simplification).
  The shrunk copies sit 0.5 / 1.6 um (median) and 2.7 / 11.4 um (99%) from the original surfaces
  (`analysis/machine/dec_check.py`), far below the effects measured.
- Results:

| Jar | Shape | Oval um | Bulge r | Local lumps um | Signs | Group |
|---|---|---|---|---|---|---|
| UC7708 | 74 mm wide, 83 mm tall, 1 lug found | 121 | -0.76 | 54 | 2/4 (no V3) | tight and smooth |
| UC7707 | 76 mm wide, 107 mm tall, 2 handles | 211 | -0.73 | 293 | 2/4 (no V3) | rough (lumpy) |
| UC41211 | bowl 148 mm wide, 64 mm tall | 715-898 | -0.79 | 75 | 3/4 (no V3) | big oval, smooth; but see caveat |

- None follows the bulge law (V3), so none is a vertical-working case on the one reliable sign.
- UC41211 caveat: the scan leaves an open rim gap (stated in its notes). The "handle" found is
  probably that gap, so V2/V4 mean nothing here. As with Vase-3, a wide bowl needs the bowl-specific axis
  fit before its oval can be trusted.
- Catalogue records for these three were not found (the UCL search page returned no record link).

### UC41211 bowl axis fit (`python -m stonevessel.bowl`)
- The axis fit converged at a 2.7 / 4.3 deg tilt; residual rms 411 um before slicing. Usable heights: 10-46 mm
  of 64 mm.
- Oval, mid-body (z 15-31 mm): 670-870 um, with a steady direction (175-8 deg). It drops to about 360 um at
  z 36-41 mm. The top slice (2.75 mm) is the rim gap and the bottom slice (1.5 mm) is the base, so both are excluded.
  Median 790 um; rms after removing the oval 150 um.
- Oval does not follow the bulge (r -0.33); it shrinks as the bowl widens.
- Caution: the Publish scan is two shells registered rigidly at the rim (object notes). A steady oval could be a
  real shape or a registration error between the shells. A second capture or the native files would settle it.
  Until then, UC41211 is "large oval, unconfirmed" and adds nothing to the vertical-working case.

### UC41211: does the oval come from the shell join? No (`analysis/machine/uc41211_shells.py/.txt`)
- The two "shells" are the measured exterior (1.20 M faces) and interior (1.03 M faces) surfaces, joined only by
  a rigid registration at the rim. A rigid move can't change the shape of either shell, and the join runs all the
  way round the rim, so it has no direction to set an oval.
- **Exterior shell alone:** oval 720-860 um over the body (R 50-72 mm), long axis steady at 81-91 deg, no data
  gaps round any slice.
- **Interior shell alone (same frame):** oval only **38-56 um** (rising to 100-235 um near the worn rim).
- So the outside is oval and the bowl's cavity is round to about 50 um. The join is excluded. The same frame gives
  a round interior, so a tilted or wrong axis is also excluded.
- What's left: a real outside oval, or an error in how the exterior scan was stitched. That is the same pattern as
  the Petrie jars (outside oval, bore on its own axis).

### Revopoint reference ball vs the UC41211 oval (`analysis/damage/sphere_oval_revo.txt`)
The user's petrie-1225-calibration.zip is identical (same checksums) to the copy we already had. Its 25.4 mm ball
gives a 2-per-turn oval of **2.4-7.4 um**, in a fairly steady direction (consistency 0.71-0.92). Even a size-squared
worst case at the bowl's 148 mm (x 34) is about 80-250 um, a third or less of the bowl's 720-860 um exterior oval.
The bowl's own interior, in the same scan, is round to 38-56 um. So the Revopoint scanner can't plausibly make this oval.
What's left is a stitching error specific to the exterior capture, which only the native Revopoint project
(`petrie-1225-native-revopoint.zip`, Source/data/...) can rule out.
