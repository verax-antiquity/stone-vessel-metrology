# Worked vertically, not lathed? (18 Dec 2026)

## 1. Simulated vertical work beside the handles (flankpass.py, flankpass_fit.py)
Perfect copies of real jars (same profile, angle grid, handle gaps, 10 um noise) with different
ways of working added, measured exactly like the real scans.

- Narrow side passes (tool 40 deg off the handle, 30 deg half-width): too much 4-lobe shape. Real
  jars are a clean oval (UC5408A 4-lobe 36 um vs oval 737 um).
- Passes that stop at the handle underside: dip ends sharply (fade 0). Real dip carries on above
  at about 0.35-0.5 of its depth.
- **Best fit** (grid search; score < 1 = within noise on all five measures, UC5408A and UC15607):
  - broad removal on each handle side (half-width 75-110 deg);
  - centred about 20 deg off the handle toward one turning side (deeper flank 1.5x on UC5408A,
    about 4x on UC15607, same side at both handles);
  - full height, removal following the bulge (most where the body sticks out);
  - peak depth about 1.2-1.6 mm.
- UC4356 and UC6226 fit more loosely (score about 5). Their dip follows the body less closely
  (correlation -0.5 to -0.7 vs model -1.0), and they carry more 4-lobe.

## 2. Oval law (oval_law.py)
Oval amplitude vs radius up the jar:
- UC5408A and UC15607: r = 0.98, oval falls to zero at the narrowest radius = **bulge law**.
- UC14996, UC4978 and UC5607: bulge law, looser (r = 0.69).
- UC4356 and UC6226: rising but not clean.
- UC15603: reversed (oval grows toward the neck).
- UC15606: constant about 100 um.
- **No jar follows the proportional law** (oval ∝ R). An oval chuck, a scaled ellipse or a tilted
  set-up would give that. A straight abrader pressed vertically along the side gives the bulge law.

## 3. Lathe vs vertical table (lathe_vs_vertical.py -> .txt)
Signs:
- V1 oval above scanner floor
- V2 oval locked to handles
- V3 oval follows bulge
- V4 flank dip
- V5 bore off the outside axis

| group | vertical signs |
|---|---|
| UC5408A, UC4978 | 5/5 |
| UC15607, UC14996, UC15581 | 4/4 |
| UC6226 | 4/5 |
| UC4356, UC15626, UC4354, UC6192, UC15585 | 3/4 |
| UC15606, UC15604, UC15658, UC15719 | 1/4 (oval real but not handle-locked) |
| ME5/7/8 | 3/5 (handle-locked, no bulge law) |
| UnchartedX Vase, Vase-1, Vase-3B, Vase-5 | **0** (lathe-like at scanner limit) |
| Vase-2 | grid values are an axis-fit failure; measured directly it is at the scanner limit (analysis/vase2) |
| Replicas RV1-3 | 1-2/4 (oval not handle-locked) |

## Reading
Most Petrie handled jars carry the signature of **vertical working from the two handle
directions**: a straight abrader pressed and drawn up and down the side facing each handle,
biased to one turning side, with the jar turned 180 deg between sides. This was on top of an
outline already fair to a template. The bore was drilled on its own axis. A handful of Petrie
jars (UC15606, UC15604, UC15658, UC15719) show no handle-locked work; their smaller ovals point
to some other method or just loose turning. The UnchartedX vases show no vertical-working sign at
the scanner's resolution and look lathe-turned.
