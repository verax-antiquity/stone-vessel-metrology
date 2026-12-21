# Which Manchester Museum scans are maceheads? (21 Dec 2026)

Source: ScanCivilization, *Manchester: 3D scans of objects and vessels from Manchester Museum*,
doi:10.5281/zenodo.24487873 (Revopoint MetroX, CC BY 4.0). The deposit says it includes "vessels, plates and
maceheads" but does not say which accession is which, and the museum's online records were not found. The
classification below is by shape only (`manc_views.png`, `manc_flat.png`: point clouds on the principal axes) and
the deposit's processing notes. It needs checking against the museum's catalogue.

| Accession | Size (mm) | Shape | Reading |
|---|---|---|---|
| 1028 | 84 x 84 x 29 | flat cone, central hole ~6 mm | **disc macehead** |
| 2436 | 73 x 72 x 24 | flat cone, central hole ~5 mm | **disc macehead** |
| 2788 | 78 x 78 x 21 | flat cone, central hole ~7 mm | **disc macehead** |
| 7254 | 125 x 43 x 28 | pointed oval, drilled hole in the middle; one side only scanned, reverse and lower bore not measured | **pointed-oval macehead** (or similar hafted head) |
| 2801 | 190 x 190 x 50 | broad flat cone with a small central hole | possible macehead, large for one; or another object (check) |
| 1626 | 232 x 232 x 72 | shallow bowl with a hole in the base | bowl or plate |
| 11078, 11337, 6775 | 90 to 183 wide | shallow bowls and plates | vessels |
| 11087 | 77 x 77 x 32 | solid dome (closed mesh) | calcite bowl, a known modern forgery (museum) |
| 2700, 9514 | 164 and 74 tall | jars (9514 barrel-shaped, collar at mouth) | vessels |
| 2823, 3083, 4523 | 99 to 257 wide | jars, 2823 and 4523 with lug handles | vessels |

So the likely maceheads are **1028, 2436, 2788 (disc) and 7254 (pointed oval)**, with 2801 uncertain.

Notes for a macehead study:
- Our jar pipeline cuts horizontal slices around a tall axis; these objects are 21 to 29 mm thick, which is why they
  failed it (modref). They need a different method: fit the hole (cylinder or cone) and measure the body's roundness
  about the hole's axis, the hole's straightness and taper, and the hole's offset from the body centre.
- The disc maceheads' notes say exterior and interior both passed the documented rigid registration, with open
  scan boundaries; 7254 is one-sided. The Revopoint reference ball gave 2.4 to 7.4 µm oval (paper 1); there are no
  repeat captures, and the native Revopoint project is in the deposit.

## Flat-object measurements (`flat_objects.py`, `flat_objects.txt`)
Method in the script's header: surfaces classed by which way they face (rim, hole or inner wall, top, bottom), so
shallow faces do not spoil the roundness numbers. All values are medians over height or radius bands, µm unless
marked; Revopoint, one capture each.

| Object | Rim oval / out-of-round | Hole or inner wall oval / out-of-round | Inner vs outer centre | Hole straightness (rms) | Hole taper (mm/mm) |
|---|---|---|---|---|---|
| 1028 disc macehead | 191 / 163 | 43 / 39 (radius 7.8 mm) | 0.46 mm | 23 | +0.20 |
| 2436 disc macehead | 127 / 164 | 50 / 41 (5.2 mm) | 0.26 mm | 102 | +0.23 |
| 2788 disc macehead | 293 / 222 | 18 / 23 (5.9 mm) | 2.11 mm | 437 | -0.06 |
| 2801 possible macehead | 148 / 288 | 44 / 57 (6.5 mm) | - | 313 | -0.10 |
| 7254 pointed-oval macehead | not round by design | 48 / 43 (8.1 mm, short span) | - | 82 | +0.22 |
| 11087 calcite bowl, **modern forgery** | 130 / 148 | 34 / 75 | 0.16 mm | 61 | |
| 11337 bowl | 199 / 175 | 101 / 82 | 0.35 mm | | |
| 11078 bowl | 239 / 224 | 157 / 138 | 0.62 mm | | |
| 6775 plate | 322 / 283 | 214 / 229 | 0.90 mm | | |
| 1626 bowl, hole in base | 259 / 366 | 150 / 225 | 1.18 mm | | |

Readings (first look):
- **The macehead holes are far rounder than the heads**: 18 to 50 µm oval against 127 to 293 µm for the rims.
  Same pattern as the Petrie jars (bore rounder than the outside, paper 2): the hole was made by a rotating tool,
  the body by other means.
- **Holes are off the body centre** by 0.26 to 2.1 mm, and two of the three disc holes taper (+0.2 mm of radius per
  mm), as a cone-shaped drill or drilling from one side would leave; 2788's is near straight but kinked (437 µm).
- **The faces are not square to the hole**: top-face tilt 0.26 to 2.2 mm across the face. Body and hole were not
  made in one set-up.
- **The modern forgery is the best of the flat objects** (rim 130 µm, inner 34 µm, centred to 0.16 mm), but it is
  about ten times less round than the UnchartedX vases (14 µm, paper 3): this known fake is not machine-precise.
- Bowls and plates: 199 to 322 µm rim oval, in the handmade and Petrie range.
- Cautions: 1626's 'inner' bands sit at the rim's radius (flare), so its inner numbers mix surfaces; 7254 is
  one-sided and pointed, so only its hole is meaningful; 2801's identity is unchecked; top/bottom tilt on a
  conical face is partly the cone, not only misalignment. Values well above the ~40 µm significance level are the
  ones to trust; the hole ovals (18 to 50 µm) are at that level, so "round to about 50 µm" is the safe reading.
