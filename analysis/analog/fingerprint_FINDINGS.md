# What do the "discrete arcs" tell us about the method? (21 Dec 2026)

Script: `fingerprint.py`, output: `fingerprint.txt`. Each outline is scored three ways:
- step: how step-like the curvature is. Arcs joined end to end give steps; smooth machines do not.
- ripple: µm rms left over after a smooth fit with knots every 4 mm.
- period: the strongest regular wavelength between 0.5 and 4 mm, compared with the median power in that band. Noise alone scores about 5 to 10.

The same scores were run on synthetic controls built on the PV001 shape.

## Controls
| Control | step | ripple µm | period |
|---|---|---|---|
| Smooth machine (cam discs, peg board, batten) | 0.31 | 1.9 | 7 |
| CNC G01 straight lines, 1 mm | 0.43 | 3.0 | 19 |
| CNC G01 straight lines, 2 mm | 0.49 | 4.4 | 117 |
| CNC ball-nose scallops, 0.5 mm stepover | 0.31 | 2.8 | 255 |
| Hand facets 2-8 mm, then light sanding | 0.37 | 13.2 | 78 |

## Scans
- Clean UnchartedX scans:

  | Scan | step | ripple µm |
  |---|---|---|
  | PV001 | 0.36 | 3.4 |
  | Vase-5 | 0.39 | 3.5 |
  | Vase-5-WM | 0.39 | 5.6 |

  Their ripple is the same as the modern CNC median (3.5 µm). Handmade scans are about 10 µm and Petrie scans about 8 µm.
- The high UnchartedX median (20 µm) comes from three scans:
  - Vase-1: raised ribs.
  - Vase-2B and Vase-3B: poor second captures, with a step score of 0.74 to 0.85.
  - Vase-2 and Vase-3 (20-28 µm) still include handle and lip detail. They should be rechecked with those parts masked.
- None of the groups shows step-like curvature. Medians are 0.31 to 0.39 and sit between the smooth control and the 1 mm G01 control.
- There is no strong regular period in PV001 (17) or in Vase-5-WM (18). The CNC scallop and 2 mm G01 controls score more than 100.

## Answer to the question
1. Arcs fit every group, handmade ones included (`findings_profiles.md`). "Made of arcs" therefore does not point to any one method. Hand faceting would leave about 13 µm of ripple and a faceting period. The clean UnchartedX scans show neither.
2. A faceted template rounded by hand would carry the same faceting signature into the stone. That signature is not seen.
3. 1970s-80s CNC (G01 lines and G02/G03 arcs; CAM biarc fitting; true spline interpolation came only in the 1990s-2000s) would most likely leave a regular stepover or chord period, unless the part was polished afterwards. That is not seen either. Polishing can remove it, so CNC is not ruled out, only not indicated.
4. The clean scans are best matched by a smooth continuous generator:
   - the cam-disc or peg-board machines (raised-cosine sums, which have smooth curvature by design);
   - a batten;
   - any method followed by polishing.

   The arc fits describe the shape. They are not evidence that the shape was made as separate arcs.

## Handles masked (fingerprint_masked.py, fingerprint_masked.txt)
Lip, neck and base cropped (8-80% of height kept); radius = median over angles, which already rejects handles.

| Scan | step | ripple µm | period | bumps round the circumference (mm, median / worst) |
|---|---|---|---|---|
| PV001 | 0.28 | 2.8 | 20 | 0.03 / 0.08 |
| Vase-5 | 0.33 | 2.7 | 25 | 0.05 / 0.23 |
| Vase-5-WM | 0.42 | 4.7 | 10 | 0.06 / 0.17 |
| Vase-2 | 0.37 | 32 | 49 | 0.47 / 1.57 |
| Vase-3 | 0.29 | 26 | 38 | 0.71 / 1.38 |
| Vase-1 (ribs) | 0.26 | 22 | 132 | 0.11 / 0.21 |

- The handles were not the cause. Vase-2 and Vase-3 are rough at every height: they carry 0.5-0.7 mm bumps round the circumference that an off-centre plus oval fit cannot explain.
- PV001 and Vase-5 have bumps 10-20 times smaller than that.
- Whether Vase-2 and Vase-3 were made less precisely, or their scans are worse, cannot be told from these files.
- With the lip and base cropped, PV001 and Vase-5 match the smooth-generator control closely: 2.7-2.8 µm against 1.9 µm.
- Vase-1's strong period (132) comes from its raised ribs, which repeat at a regular spacing.
