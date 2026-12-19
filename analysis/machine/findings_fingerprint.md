# Machine fingerprints: simulated methods vs real scans (18 Dec 2026)

Script: `fingerprint.py`. Output: `fingerprint.txt` and `fingerprint.json`.

## What was compared

Every real scan (damage masked) and every simulated jar went through the same measures. They are taken on what is left after removing the centre, the oval (k = 2) and the handle pattern (k = 4):
- **rms3:** size of the remaining unevenness.
- **slope:** how the unevenness falls off with lobe count.
- **Lz:** how far up the jar one shape error runs before it changes (the height at which the pattern's correlation with itself drops below 0.5).
- **comb:** whether N, 2N and 3N lobes stand out together, the signature of a set number of stops.

The simulated jars were sampled on UC4356's real grid, including its handle gaps, with tumble polishing and scanner noise added:

| Model | What it simulates |
|---|---|
| LATHE | fixed axis, tiny chatter, 5 µm spindle oval |
| TEMPLATE | a profile error the same at every angle, plus light hand finishing |
| MILL-N | your vertical-pass idea: N passes, each a flat facet the full height, with depth and index errors |
| MILLSEG | the same, but each curve segment cut separately (3 segments) |
| HAND-L | random abrasion, with errors running about L mm in height |

## Results

| | rms3 (µm) | slope | Lz (mm) | comb |
|---|---|---|---|---|
| Petrie jars (typical) | 40–250 | about −1.0 to −1.3 | 4–28 (one 54) | 1.1–1.7 |
| UnchartedX vases | 13–36 | −0.1 to −0.6 | 2–4 | 1.1–1.3 |
| LATHE | 2 | about 0 | 2 | 1.1 |
| TEMPLATE | 13–16* | −1.4 | 12–18 | 1.4 |
| MILL-12 / 24 | 75–440 | −0.4 to −1.0 | full height (52) | **6–7** |
| MILL-48 | about 22 | −0.6 to −1.0 | full height | 1.6–2.4 |
| MILLSEG-24 | about 75 | −0.5 to −0.7 | full height | **6.4–6.7** |
| HAND-6 | 31–35* | −0.9 | 10 | 1.2–1.4 |
| HAND-15 | 31–52* | −0.7 to −0.9 | 20–22 | 1.4 |

\* The size (rms3) is set by my choice of model, so only the slope, Lz and comb columns can be compared with the real jars.

## Reading

1. **The Petrie jars look like abrasion with no rhythm.** Their slope (about −1), Lz (4–28 mm) and comb (about 1.3) sit in the HAND range and the TEMPLATE-with-hand-finishing range.
2. **Simple vertical passes with a set number of stops do not fit,** as modelled:
   - With up to about 24 stops, the stops show up strongly (comb 6–7). No real jar does that (largest 1.7).
   - With any number of stops, a pass that runs the whole height (or a whole curve segment) at constant depth keeps its error all the way up (correlation stays at 1.0). The real jars lose theirs within 1–3 cm.
   - So if a vertical-pass machine was used, the cutting depth must have wandered along each pass by about the same amount as the stops' own errors. That is no longer different from hand abrasion. Or a lot of hand finishing removed the passes.
3. **Turning (lathe or template) fits the UnchartedX vases.** What is left on them is scanner-level noise (Lz 2–4 mm, flat spectrum). It is consistent with turning on a fixed axis, but also with any method followed by very good finishing. At these levels the scans cannot tell which.
4. **What a template sweep and hand work can't explain on the Petrie jars:** the oval and the dip that line up with the handles (removed before these measures). These two are the strongest machine-related signal we have. A method has to explain why the jar comes out narrower next to the handles.

## Limits

- These are toy models with amplitudes I chose. Only the shape-of-error measures (slope, Lz, comb) can be compared.
- The mill model assumes a rigid cut. A hand-guided cam or follower with play would blur toward HAND.
- Stop counts above about 40 can't be tested on this grid.
