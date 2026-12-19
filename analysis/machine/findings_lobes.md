# Lobe search: is there a preferred number of facets per turn? (18 Dec 2026)

Scripts: `lobes.py` (spectra) and `lobes2.py` (peak test). Outputs: `lobes.txt`, `lobes2.txt` and `lobes.json`.

## Data and method

- **Data:** out-of-round grids with 120 meridians (3° apart), handle zones left out, damage masked, one slice every 2 mm of height.
- **Per slice:** fit k = 3–40 lobes per turn and record each one's amplitude and angle.

## First attempt: do the lobes stay at the same angle all the way up?

This was not selective. Almost every k on every real jar is "coherent" up the height, because any smooth body has a shape that changes slowly with height. So this measure can't tell a facet pattern from an ordinary uneven surface. The synthetic jars (perfect shape plus noise) are not coherent, as expected.

## Peak test

- Fit a smooth falling line to each spectrum (log amplitude against log k) and look for any k at more than 2.5× that line.
- Also look for a set of N, 2N and 3N together. That is what a fixed number of turning positions (N stops) would give.
- The synthetic copies (same handle gaps, no real shape) produce **no** peaks, so the gaps alone do not create peaks.

## Results

1. **No preferred number of stops between 3 and 40.**
   - No jar has an N, 2N, 3N set above 2× its smooth spectrum, apart from N = 4 (next point).
   - No k other than 4 repeats in both captures of a jar, with one exception: k = 10 on UC5408A.
2. **k = 4 is the handle pattern.** Two handles plus the dip beside each one make a 4-per-turn shape. It appears on UC15607, UC4356, UC4978, UC5408A, UC6226 and UC15682.
3. **UC5408A's extra peaks (6, 10, 12) are probably leakage.** They are all even numbers. This jar has a strong oval (about 550 µm), and the two handle gaps (180° apart) spread an oval into even k. It is not evidence of a 10-stop setup.
4. **The spectra fall off smoothly.**
   - Petrie jars: slope about −1, the usual pattern for a surface worked by hand or by abrasion, with no rhythm in it.
   - UnchartedX vases: flatter (−0.3 to −0.7), because they are near the scanner's noise floor.

## Limits

- Meridians are 3° apart, so patterns with more than about 40 lobes per turn (fine indexing) cannot be tested here. A native-mesh version could go higher.
- Facets from turning between cuts could have been removed by later polishing or tumbling. So no facets argues against an indexed set-up only if nothing removed them afterwards. A facet pattern that survived would have to be under about 10–30 µm (the spectrum level at k 10–30).

## Odd vs even lobing: spindle or rolled/supported? (lobes_ux.py / .txt, 18 Dec 2026)
- **Method:** split each slice into the part a caliper sees (even: oval, 4 lobes…) and the part it cannot (odd: 3, 5, 7 lobes), using opposite angles, with no high-lobe fitting.
  - A first attempt fitting lobes 2–7 directly was unstable because of the 70°+ handle gaps on the UnchartedX grids. It gave large spurious 3-lobe values and was replaced.
- **Synthetic round jars** with the same gaps and noise: even ≈ odd ≈ 5–10 µm.
- **UnchartedX:**
  - Vase: 10 / 10 µm. This equals its synthetic twin, so no lobing is detectable.
  - Vase-5: 12–17 µm.
  - Vase-1: 25–32 µm.
  - No odd preference.
- **Petrie:** even 76–531 µm (the oval) against odd 29–88 µm (ratio 0.1–0.8). The odd lobes are real (above the synthetic level) but always smaller than the even part.
- **Replica RV1:** 86 / 50 µm (0.58).
- **Verdict:** no jar shows the odd-lobed, constant-width signature of rolling, two-point support or centreless rounding.
  - The UnchartedX pieces are too round for any lobe pattern to show (at the noise level). That fits a fixed spindle plus lapping, but does not prove it.
  - The Petrie jars' error is mostly the caliper-visible oval, so calipers would have shown it.
