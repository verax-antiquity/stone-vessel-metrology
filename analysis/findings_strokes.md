# CONCLUSION: no tool marks detected

No tool marks are visible or measurable in these scans. The "patch", "stroke",
"course" and "width" statistics in the original write-up below are explained by
the method and the scanners, not the stone:

1. Patches: the 12 deg high-pass filter turns random noise into blobs of filter
   size. The calibration spheres show the same blobs.
2. Width fixed in degrees and widening with radius: the filter was set in degrees.
   With a mm filter the residual widening tracks scan roughness/noise, not stone.
3. Similarity with the next 8 mm band only: scanner/mesh smoothing of 1-2 mm shared
   by touching bands.
4. Breaks at the same height all round: Keyence height-stitching (sphere scores
   higher than jars; ring view shows offset steps on UC15603).
5. Patch shape: rounded on jars and spheres alike; no V or scoop profile.

The original write-up compared jars against a shuffled null; the correct control
is the calibration spheres, on which most of these statistics look the same.

What stands (hundreds of um and up): simple-curve profiles, axis drift base to
rim, off-centre neck collars, two quality groups, ME3 separate set-ups.
Seeing real tool marks needs silicone moulds, microscopy or raking-light photos
of the stone.

---

# Tool-mark patches: length, alignment, width, shape (all scanners)

Tools: `stonevessel/strokes.py` (length, breaks, width), `stonevessel/patchshape.py` (cross-section),
scratch scripts for alignment / seams / depth-vs-width. Data: `analysis/strokes/*.json`.
Scanners: Keyence VL-500 (Petrie-0525, 20 UC jars + sphere), Revopoint MetroX (Petrie-1225,
7 UC jars + sphere), UnchartedX structured light (old vases), unknown (ME1-ME8).

## 1. Not long strokes: short patches
- Marks stay alike for ~1-5 mm up the wall and ~1-3 mm sideways (patches 1-2x taller than wide).
- A patch pattern carries into the next 8 mm band (similarity 0.1-0.5, null ~0) but not beyond.
- A weak bottom-to-top link remains (the earlier "vertical stripe" V test) - the faint common part of many short patches.
- Calibration spheres: no vertical stacking (Keyence 0.0, Revopoint 0.02 band-to-band).
- Same on all three vessel scanners. Validated on synthetic full-height / per-curve / short / noise fields.

## 2. Breaks at the same height all round ("courses")
| | breaks same height | null |
|---|---|---|
| Keyence jars | 0.19-0.68 | ~0 |
| Keyence sphere | 0.81-0.83 | 0.14-0.19 |
| Revopoint jars | 0.18-0.43 | ~0 |
| Revopoint sphere | 0.14 | 0.01 |
Keyence sphere shows it strongly -> Keyence scans have horizontal seams. Revopoint sphere shows it weakly, its jars 1.3-3x more.
Break spacing irregular (2-12 mm, cv 0.3-1.5). Reading: courses probably partly real, partly scanner; not settled.

## 3. Width
- In degrees roughly constant (~6-7 deg); in mm grows with radius.
- With a filter fixed in mm: Keyence UC jars still ~R^1; old vases / ME / UC15581 weaker (R^0.3-0.6, filter-dependent).
- Revopoint jars also widen with radius (UC15682 R^0.9, UC18648 R^0.9-1.3, UC19201 R^0.5-0.8, UC6347 R^0.8-1.3) -> not just the Keyence turntable.
- But width also tracks local roughness / scan noise (r up to +0.96 on UC15655): treat as unconfirmed.

## 4. Shape (V chisel vs scoop vs noise)
- Per patch and averaged over thousands: hollows and ridges both rounded (p~2), symmetric, same as both calibration spheres.
- No V-cut or scoop-with-cusps signature. Patches are 5-15 um deep over ~3 mm - at the scanner's resolution limit.
- UC15603 high-res scan gives the same answers as low-res -> native Keyence files unlikely to help. Needs moulds + microscopy.

## 5. Heat-spot (burning lens / plasma) test: depth vs width
Prediction for a defocused heat spot: wider marks shallower (band slope ~ -1, depth vs radius ~ -0.9).
Observed: wider marks are deeper on nearly all vessels (band slope +0.1 to +2), like ordinary texture. Only ME2 fits
(-1.08 / -0.90), about chance for 30 pieces. An earlier apparent signal on UC15655 / UC6226 came from large chips and a
single neck band, and vanished when only the tool patches were used. No support for a heat process from the scans.

## 6. Petrie-1225 (Revopoint) basics
9 vessels (+ UC6192, UC15603-hi): roundness 100-260 um, axis wander 0.1-1.2 mm, no indexing -> same class as the
Keyence Petrie jars. Table: analysis/summary_petrie1225.csv.
