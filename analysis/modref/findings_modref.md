# Known-method vessels: Modern Reference and Manchester Museum (19 Dec 2026)

Data: ScanCivilization (2026), Modern Reference, https://doi.org/10.5281/zenodo.24487885, and Manchester,
https://doi.org/10.5281/zenodo.24487873, both CC BY 4.0. Measured meshes ("Publish") were shrunk to 400k triangles
(about 1 um change; `analysis/machine/dec_check.py`), then put through the same out-of-round pipeline as the Petrie jars.
Scripts: `compare.py` (-> `compare.txt`, `compare.json`) and `vsigns.txt` (signs V1 to V4 from `lathe_vs_vertical.py`).
The deposit only says Handmade, Machined or Replica; the exact tools are not given.

## 1. Size of the oval (median per object, um; axis-fit failures excluded)

| group | n | oval median | typical range | fine remainder |
|---|---|---|---|---|
| Machined | 30 | 37 | 6-200 | 21 |
| Replica | 6 | 21 | 15-33 (R3, R4 failed) | 31 |
| UnchartedX | 5 | 14 | 11-38 | 21 |
| Handmade | 27 | 180 | 58-500 (O2, O3 rougher) | 130 |
| Petrie | 30 | 285 | 68-900 | 91 |
| Maximus Energy | 5 | 211 | 149-603 | 104 |
| Manchester vessels (2700, 9514) | 2 | 224-246 | | 150 |

- **Petrie sits with the handmade group, not the machined.** This independently agrees with Zhang (2026).
- **The UnchartedX vases sit with the machined vessels and the replicas**, at the level of the best machined ones.
- Manchester plates and maceheads (12-21 mm tall) mostly fail the axis fit and are excluded. The known forgery
  MAN-11087 (64 um) is a 16 mm-tall bowl, too flat to test fairly.
- **Spray vs no spray** (M1, M2): 41 vs 33 um and 20 vs 19-24 um. The scanning spray changes the oval by only a
  few um, and the optical capture of M2 gives 14 um.
- Excluded axis failures: M3, M5, M23-base, R3, R4, O3, and most Manchester flats.

## 2. The signs on real vessels of known method (one capture per object)

| sign | Machined | Handmade | Petrie | our fakes (lathe / hand / vertical) |
|---|---|---|---|---|
| V1 oval > 40 um | 13/29 | 27/27 | 30/30 | 0% / 100% / 100% |
| V2 oval along handle line | 3/8 | 11/18 | weak | 0% / 52-72% / 100% |
| **V3 oval follows the bulge** | **0/8** | **0/18** | **7/30 (strong in 3)** | 0% / 0-7% / 90-100% |
| V4 flank dip | 1/8 | 3/18 | | 0% / 35-50% / 100% |

- **V3 holds up.** No real handmade or machined vessel shows the bulge-following oval in the handle-based scoring,
  just as the fake hand and lathe jars predicted. Without the handle requirement, 1 of 27 handmade vessels (M21)
  shows it weakly. It remains the one sign that picks out the Petrie strong cases.
- **V2 on real handmade (61%)** matches the fake hand jars (52-72%), confirming V2 is close to chance.
- **V1 needs correcting.** 13 of 29 machined vessels have an oval above 40 um (up to about 200 um). An oval above
  40 um therefore does NOT rule out machine work on its own, though Petrie ovals (median 285) are well above the
  machined median (37). Our perfect-lathe fakes were too ideal: real machined pieces can be chucked or fixtured
  slightly oval.
- **V4** is rarer on real handmade (17%) than on our fake hand jars (35-50%), which makes V4 slightly more useful
  than we thought, but it is still not decisive.

## 3. What changes in the papers
- Paper 2: V3 is now confirmed on real handmade and machined vessels. Correct the V1 claim. Add the group table.
- Paper 3: the UnchartedX vases match machined vessels and good replicas, not handmade or Petrie. Fomitchev-Zamilov
  (2026) reads this as modern manufacture. Our data cannot date them, but they are indistinguishable in roundness
  from modern machined vessels.
- Paper 1: spray changes the oval by only a few um, and machined vessels give a scanner-plus-machine floor of
  about 6-15 um at full jar size.

## 4. Are the machined-vessel ovals real, scanner-made, or our method? (`machined_oval_check.py/.txt`)
- **Our method can see a round vessel:** M32, M33 and M34 come out 6 to 7 µm oval through the same pipeline, at
  14 to 54 mm radius. The pipeline does not add ovals of 50 to 200 µm.
- **Not a fixed scanner direction:** the 11 machined ovals over 40 µm point in random directions in the scanner's
  own frame (clustering 0.09, where 1 would mean all the same).
- **Not growing with size:** oval vs radius correlation -0.25. The biggest ovals are on the smallest vessels
  (M12, M15, M16 at 14 to 25 mm radius), opposite to what a size-scaling scanner error would do.
- **Not from handle gaps:** 7 of 11 large-oval vessels have handles, against 17 of 30 small-oval ones, and their
  directions are unrelated to the handles.
- **Steady and repeatable:** within each vessel the oval keeps one direction from bottom to top (steadiness 0.85 to
  1.00) and a similar size in the lower, middle and upper thirds. M1's four captures (sprayed, unsprayed, two
  partial passes) agree on 32 to 41 µm and the same direction (179, 179, 2, 12°). M26's two captures agree on 26 µm, 90°.
- **So the ovals are real shape.** The likely cause is ordinary machining: a thin workpiece clamped slightly out of
  round springs back when released, or the part is fixtured oval. A clamping oval of that kind is the same size and
  direction all the way up, which is what we see.
- **That is exactly what V3 separates:** the machined ovals are steady up the vessel, while the Petrie strong cases
  grow and shrink with the bulge. V3 is 0 of 8 on machined vessels. The 40 µm V1 line was simply set too low for
  real machine work. It was calibrated on ideal lathe fakes.
