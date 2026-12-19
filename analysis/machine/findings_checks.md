# Checks on the major findings: fake jars and half-jar fit (Dec 2026)

## 1. Fake jars scored with the lathe-vs-vertical signs (`fake_jars.py/.txt`)
Each fake uses a real jar's grid (angles, heights, handle gaps, mean profile), 40 fakes per kind.
- LATHE fakes (round + scanner-like errors: 3-26 um oval, 20-70 um bow, 10 um noise): **0% on every sign.**
  So scanner error alone never looks vertical.
- HAND fakes (random abrasion, oval in a random direction): V1 100%, **V2 52-72%, V4 35-50%, V3 0-5%.**
- VERT fakes (flank passes beside the handles): 100% on V1-V4.

**What this means:**
- V2 (oval locked to the handles) is close to a coin toss. Its +-25 deg window covers about half the
  possible angles.
- V4 (flank dip) also fires often by chance.
- **Only V3 (oval follows the bulge, zero at the waist) separates vertical working from random hand work.**
- Jars with V3 = 1: UC5408A, UC15607, UC14996 (and UC4978, UC5607 at the weaker r 0.69).
  Jars that score only V1/V2/V4 (UC4356, UC6226, UC15626, UC4354, ...) are **not distinguishable from
  random hand abrasion** by these signs.
- The real UC5408A and UC15607 ovals sit within 5-15 deg of 90 deg from the handles, which happens about
  1 time in 6 by chance, so V2 is stronger for those two than the coin-toss window suggests.
- Repeat captures give the same signs (UC5408A x3, UC15607 x3, UC14996 x2, UC4356 x3, UC15603/04/06 x2).
  The exceptions are UC4354-hi and one UC15626-lo export, which differ on V2/V4.

## 2. Half-jar fit (`half_fit.py/.txt`)
Fit the pass geometry on the half around one handle, then score that same geometry on the other half, which
the fit never saw (lower is better):

| Jar | Unseen-half score | Best possible | Random hand abrasion | Lathe |
|---|---|---|---|---|
| UC5408A | 1.1 / 2.6 | 0.6 / 0.7 | 57 / 62 | 109 / 82 |
| UC15607 | 2.6 / 2.4 | 1.5 / 2.3 | 51 / 69 | 59 / 58 |
| UC4356 | 13 / 8 | 6 / 5 | 62 / 177 | 66 / 56 |
| UC6226 | 26 / 21 | 6 / 4 | 95 / 98 | 24 / 27 |

- **UC5408A and UC15607:** one handle's side predicts the other's. The vertical-pass reading is not
  just a fit tuned to the jar.
- **UC4356:** moderate.
- **UC6226:** fails, doing no better than lathe. Drop it as support.

## 3. Fake offset bore (`fake_bore.py`, `fake_bore_run.py`, `fake_bore.txt`)
- **The wall-map method recovers known bore offsets exactly:** 0.10, 0.25, 0.50 and 1.00 mm come back as
  0.100, 0.250, 0.500 and 1.000, with the thin side steady at 1.00.
- A centred bore gives 0.002.
- A 0.3 mm outside oval stays in the 2-per-turn term (0.300) and does not leak into the offset.
- A tilted bore gives a non-steady thin side (0.01), so a tilt can't fake the steady offsets seen on Petrie jars.
- Caveat: frame() mis-tilts a perfectly symmetric, featureless fake. Real jars have features. The fakes were
  run on their true axis, so this checks the wall measurement, not the axis finder.

## Net
- **Holds up:** bore off-axis; UC5408A and UC15607 as vertically worked beside the handles.
- **Weakened:** the V-sign counts as general evidence. For most other Petrie jars, "handle-locked oval"
  and "flank dip" are also what random hand work gives about half the time.

## 4. Bulge-sign stress test (`bulge_stress.py/.txt`)
Five jar grids, 30 fakes per cell, with scanner bow, oval and noise, then 0/10/25/40% of slices dropped plus random 30-deg gaps.
Share of fakes scoring V3 = 1:
- **Vertical passes:** normal depth 100%. Weak (0.15-0.5 mm) 90-100%.
- **Random abrasion:** 0-7%. At 3 times the size: 0-3%.
- **Lathe jar held oval in the chuck (oval proportional to radius):** 0%.

V3 is robust to scanner error and missing data. Caveat: the vertical fakes use the same pass model that V3
was designed around. It shows that V3 can't be faked by random work, a lathe or scanner error, not that a
vertical pass is the only possible cause.

## 5. Ratio correction
The handle-height "simple fraction" result is retracted (see `../ratios/findings_ratios.md`).
