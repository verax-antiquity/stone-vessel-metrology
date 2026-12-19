# Finding damage so it can be left out (18 Dec 2026)

Scripts: `damage.py` (one scan at a time) and `damage_pairs.py` (two captures of the same jar).
Outputs: `damage.txt`, `damage_pairs.txt` and `damage.json`.

## Method

For each height:
- Fit a smooth round-ish outline (angular harmonics up to 4 per turn). The fit is robust, so chips do not drag it.
- Measure how far each point sits from that outline.

A **chip** is a connected patch at least 4 cells in size that sits more than 4× the scan noise *inside* the outline, and at least 0.1 mm deep. Each patch is widened by one cell as a margin. Raised patches are counted separately as **bumps**, which are usually scan blobs.

Handle zones were already left out of these maps.

## Results

**How much is damaged.** Chips cover under 3% of the wall on almost every scan. The exceptions are the UC15585 bowl, which fails in this pipeline anyway, and UC15658 at 3%.

**Effect on the oval and out-of-round.** Leaving damage out barely changes them. For example, the UC4356 oval goes from 625 to 591 µm and UC15607 stays at about 390 µm. So **the oval and the dip are not damage.**

**Effect on fine bumps.** These drop a lot on some scans, so the fine-bump numbers were partly damage:

| Scan | Fine bumps before (µm) | After (µm) |
|---|---|---|
| UC15607-hi | 93 | 29 |
| UC15626-hi | 216 | 38 |
| UC15658 | 399 | 73 |
| UC6226 | 211 | 57 |
| UC4978 | 51 | 22 |
| UC14996-lo | 51 | 34 |
| UC4356-hi | 62 | 35 |

**UnchartedX vases.** No damage found. The numbers are unchanged: Vase 15 µm out-of-round and Vase-5 21 µm.

## Checking against the second capture

Real damage should appear in both scans of the same jar, in the same place.

| Jar | Damage found in both scans | Chance level (wrong rotation) |
|---|---|---|
| UC4356 | 65% | 5% |
| UC15626 | 42% | 0% |
| UC14996 | 13% | about 1% |
| UC15606 | 11% | about 1% |
| UC15603, UC15607, UC5408A, Vase-5 | 0% | — |

- The flagged spots on UC15603, UC15607, UC5408A and Vase-5 are small and don't repeat, so they are scan noise or capture artefacts rather than damage. One example is the 2.9 mm "hole" on UC15607-hi, which the lo capture doesn't have. They are still worth masking.

## What this means

- The large-scale findings (oval, dip, bend) stand. They are not caused by damage.
- **To be redone with the damage mask:** the fine-scale numbers, meaning bump depth and the repeat-scan match of the remainder.
- **Limit of the method:** it only finds damage that sits inside the smooth outline. A broad, shallow worn area would be taken as part of the shape.

## Redone with damage left out (`masked_remainder.py` / `.txt`)

| Jar | Fine-bump rms (µm), hi/lo scan: before → after | Repeat match: before → after | z |
|---|---|---|---|
| UC14996 | 25/48 → 24/31 | +0.24 → +0.40 | 4.7 |
| UC15626 | 213/37 → 39/37 | +0.32 → +0.46 | 5.0 |
| UC4356 | 61/36 → 28/30 | +0.41 → +0.67 | 8.7 |
| UC15607 | 92/23 → 25/22 | +0.77 → +0.76 | 7.5 |
| UC15606 | — | +0.33 → +0.36 | 3.9 |
| Vase-5 | — | +0.31 → +0.31 | 12.0 |
| UC4354 | — | +0.13 (unchanged) | 6.2 |
| UC15603 | — | +0.07 | 0.9 |
| UC15604 | — | +0.05 | 0.4 |
| UC5408A | — | −0.05 | −0.6 |

The z column is how many standard deviations the match sits above the wrong-angle baseline.

- **Fine-bump depth:** once damage is left out, it falls to 21–39 µm rms on all Petrie scans except UC4354-hi, where 246 µm is a fault in that capture. Peak to valley (90th percentile) is 67–174 µm.
- **Repeat match:** removing the damage made the match *stronger* on UC14996, UC15626 and UC4356. The chips were adding noise, not creating the match. So the fine bumps are real surface shape.
- **No change:** UC15607 and Vase-5 match the same as before.
- **No match:** UC15603, UC15604 and UC5408A still don't match.

## Rough vs smooth patches (`rough.py` / `rough.txt`)

**Method:** texture is the rms of the outline after a 1 mm high-pass, in windows 3 mm tall and 3 meridians wide, with damage left out. "Rough" means more than 2× the scan's median texture.

**Results:**
- **Texture level:** the median is 5–20 µm on Petrie scans and 9–16 µm on the UnchartedX scans. That is close to the scanner's noise floor.
- **Rim:** the top 15% is always the roughest (25–45% of it counts as rough, against 5–10% elsewhere). Edge and curvature effects in the scan are the likely cause, more than wear.
- **Repeat check:** texture maps from two captures match about as well when one is turned to a *wrong* angle (0.3–0.8) as at the right angle. The right angle adds only 0.05–0.17. So the texture mostly follows height, which is scanner and geometry. Only a small part is a real rough patch in a fixed spot (about 3–6 standard deviations above chance on UC15606, UC15607 and UC15626).
- **UC15658:** smooth texture apart from its chips (median 5.4 µm). Its damage is knocks, not a pitted or weathered surface.

**Limits:** with this grid (3° between meridians, about 1.5 mm at the wall) pits smaller than about 1 mm can't be seen. A real pitting map needs the native-resolution mesh (Keyence point spacing is tens of µm), working on mesh patches rather than profiles.

## Native-resolution pitting: UC15658 (`pits.py`, `pits_*.png` / `.json`)

**Method:**
- Use the full mesh, with points about 0.2 mm apart, so pits of about 0.5 mm and up can be seen.
- Take only the outer wall, leaving out the handle zones and the top and bottom 3%.
- Unroll it into a flat map.
- In each 2×2 mm patch, fit a smooth quadratic surface and measure each point's height above or below it.
- A **pit** is at least 3 points within 0.5 mm of each other, each more than 4× the scan noise below its patch surface.

**Controls:**
- **SYN-UC15658:** a perfect surface with 20 µm of scanner noise added, sampled like the real scan. It gives pits on only 0.02% of points, so the method does not invent pits from noise.
- **UC15655:** a second real basalt jar, for comparison.

| | UC15658 | UC15655 | Synthetic |
|---|---|---|---|
| noise (µm) | 3.9 | 5.1 | 18.8 (as built) |
| median roughness per patch (µm rms) | 2.8 | 4.3 | 19.3 |
| points in pits | 4.2% | 1.4% | 0.02% |
| pits in lower / upper half | 0.1% / 6.2% | 0.7% / 1.9% | 0 / 0.04% |

**What the UC15658 map shows:**
- **Impact crater:** one roughly round scar about 20 mm across, centred about 78 mm up. It has a rough edge ring, like a crater left by a blow.
- **Damage beside a handle:** a second cluster sits right next to one handle zone, at 70–85 mm.
- **Line round the top:** a continuous band near the top edge, at about 93 mm. That is the rim or neck edge seen as a feature, not pitting.
- **Body:** below about 65 mm the body has almost no pits, and roughness is 2–5 µm. It is **very smooth**.

So UC15658's damage is a few knocks on the shoulder and near a handle. It is not pitting or weathering, and the lower body is as smooth as the scan can show.

**UC15655:** this jar has small pit clusters (a few mm) scattered over the whole body. In basalt these could be natural gas bubbles (vesicles) opened up by polishing, rather than wear. A photo would tell.

**Caveats:**
- Patches with fewer than 25 outer-wall points were skipped, which leaves the white gaps on the map.
- The "Publish" meshes may have been lightly smoothed by the processing software. The very low noise (4–5 µm) hints at that, which would hide the finest pitting.

## Is the dip and oval by the handles a processing artefact? (`dip_mesh_check.py`, `sphere_oval.py`)

1. **Measured, not filled in.** On UC4356-hi, UC15607-lo-30deg and UC5408A-lo, triangle size, point spacing and fine texture are the same in the narrow zones next to the handles (radius 0.3–0.7 mm below the ring median) as in the wide zones at 90° (0.5–0.7 mm above). Hole-filled or interpolated areas would show larger or more even triangles and smoother texture. So the dip is in measured surface.
2. **The Keyence reference sphere, scanned the same way, is round.** Its oval is 7–17 µm (median), at most 30 µm. The jars show 300–1500 µm. The scanning and processing pipeline does not put a large oval into a round object, at least at sphere size (25 mm).
3. **Raw and Publish files.** The dip is in both the raw export (`-lo`) and the Publish version (`-lo-pub`) of the same capture, which are stored at different azimuths. It is also in captures taken with the jar placed differently (the `-30deg` captures). It stays with the handles, not with the scanner.
4. **Its position does not fit shadowing.** It is deepest 10–25 mm *below* the handles and fades *at* them. The scanner's blind spots are right beside and under the handle. That is where hole-filling would be, and where the dip is weakest.

**Not excluded:** a stitching or registration error that grows with object size. The sphere is small and has no handles. The one Revopoint jar with handles (UC15682, a different scanner and software) shows only a small dip (mean +7 µm, deepest −223 µm), so this is worth watching. The decisive control would be a modern lathe-turned jar *with handles* scanned on the same Keyence, which the npj control set may contain.

### Is the reference sphere oval? (`sphere_oval2.py` / `.txt`)

Yes, slightly, and consistently.

| | Value |
|---|---|
| 2-per-turn (oval) amplitude, median of 12 full-turn slices | 7.4 µm (hi scan), 7.8 µm (lo scan) |
| Same oval with only noise (shuffled residuals) | about 2.5 µm |
| 3- to 6-lobe shapes | 2–4 µm |
| Oval direction consistency between slices (1 = always the same) | 0.90 / 0.83 |

So there is a real oval of about 7.5 µm in the same direction through the ball, about 0.06% of its 12.7 mm radius. Calibration spheres are normally round to under 1 µm, so this almost certainly comes from the scanner or processing.

**Scaled to a jar:** at 30–50 mm radius the same error would be about 20–40 µm, if it grows with size. The Petrie jars show 300–1500 µm, 10–40× more, so the scanner's own oval is a small part of what we see. The UnchartedX vases (oval 3–26 µm) are at the same level as this scanner error. Their oval can't be told apart from zero.
