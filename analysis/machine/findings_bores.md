# Bores: inside vs outside (18 Dec 2026)

Data: analysis/machine/bores_dir.txt (script bores_dir.py, analysis bores_dir_an.py), 20 scans with enough inside captured.

## 1. Most Petrie bores are ROUNDER than the outside
- Outside oval is typically 110–370 µm; inside is typically 28–91 µm on the same slices.
- Examples: UC6226 366/46, UC5607 285/91, UC5408A 280/32, UC15655 319/38, UC15629 197/49 (outside/inside, µm).
- This replaces the earlier "inside is about as oval as the outside" claim, which came from the slicing bug.
- A round bore with an oval outside fits drilling the bore (tube drill or similar) and shaping the outside separately and less accurately.
- It is hard to explain with a scanner or pipeline error, which would distort inside and outside alike.

## 2. The large inside ovals are poor captures
- ME1, ME4, ME6, UC15658 and UC15719 show inside ovals of 600–1650 µm, but their direction is erratic (consistency 0.25–0.36).
- They are small or partial views into the mouth, not measured bores. UC15719 has a step in the bore.

## 3. Directions
- On most jars, inside and outside ovals point in unrelated directions (median difference 30–70°; chance would be 45°).
- Aligned exceptions: UC6226 (14°), ME7 (12°), UC15682 (22°). For those three, a shared distortion or a thin, even wall cannot be ruled out.
- Scanner-frame test: across 17 jars with a steady outer oval direction, the directions do not cluster (0.09, random about 0.24).
  - So the ovals do not follow the scanner's axes. This is against a scanner or stitching distortion common to every scan.

## Verdict
The outer ovals belong to the jars, not the scanner or pipeline. The bores were made more accurately than the outsides.

## UnchartedX bores (bd_ux, 18 Dec 2026)
| vase | inside captured | bore-centre offset (median) | inner oval | wall varies around |
|---|---|---|---|---|
| Vase (PV001, CT) | 1–113 mm, 280° median coverage | 0.02 mm | 8 µm | 0.12 mm |
| Vase-1 | 72–145 mm, 230° | 0.16 mm | 12 µm | 0.46 mm |
| Vase-5 | 81–125 mm, 195° | 0.06 mm | 18 µm | 0.31 mm |

- Petrie jars: bore offset 0.8–2.5 mm, inner oval 30–90 µm.
- UnchartedX inside and outside share one axis to within about 0.1 mm. That is the "same set-up turned both" (lathe-like) pattern, the npj paper's sign of turning.

## Does partial inside coverage inflate the offset? (bore_arc_check.txt)
- The well-covered UnchartedX bores were cut down to random 180–230° arcs, like the Keyence captures.
- The median offset stays the same: Vase 0.049 → 0.050 mm, Vase-5 0.45 → 0.39 mm on fully covered slices.
- But 10% of the cut-down slices jump to about 2 mm.
- **Verdict:** partial coverage does not explain the Petrie *median* offsets of 1–2 mm, but single slices can be off by 2 mm. The median is the figure to use.
- Vase-5 comes out at 0.45 mm on fully covered slices against 0.06 mm in the main run, so its exact value is uncertain. It is still well below the Petrie jars.
