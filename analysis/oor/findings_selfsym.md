# Are the ovals symmetric with themselves? (18 Dec 2026)

Data: oval_selfsym.txt (script oval_selfsym.py). The script fits lobes k=1–4 on each height slice and rebuilds the oval with its k=3 and k=4 parts. It then compares the two bulges with each other, and the two flats with each other.

## Which results count
- Only the larger ovals (over about 300 µm) give a clean answer. On small ovals (under about 150 µm), the fine 20–40 µm bumps are a big share of the oval, so the imbalance reads 20–80% whatever the shape.
- Rows with impossible ovals (UC15585-lo-30deg 157 mm, UC15719, Vase-2/3 not in the bowl set-up) are frame failures and are ignored.

## Strong ovals are near-perfect ellipses
| jar | oval µm | bulge/flat imbalance | bulges off 180° | repeat scans agree? |
|---|---|---|---|---|
| UC5408A (3 scans) | 550–620 | 3–5% | 4° | yes |
| UC6226 | 440 | 5–7% | 5° | (one scan) |
| UC15607 (3 scans) | 530–680 | 5–19% | 14° | yes |
| UC4356 (3 scans) | 720–800 | 10–13% | 10–12° | yes |
| UC15658 | 295 | 8–12% | 10° | |
| UC4978 | 606 | 9–13% | 18° | |

- An imbalance of 5–10% on a 600 µm oval is only 30–60 µm. That is the size of the jar's own fine bumps.
- So the two halves of these ovals are equal within the jar's general roughness.
- A sag or wobble usually gives an egg or teardrop shape (strong k=3). Here k=3 is only 7–23% of k=2.

## Exception
- UC15626 and UC26282 are lopsided (k=3 larger than k=2). Their 'oval' is more of a one-sided bulge.

## What it means
- A clean, symmetric oval is what a two-sided process leaves. Examples: working from two opposite sides, a mounting that pinches across one diameter, or a plan that deliberately makes the jar oval.
- Random sag or vibration is less likely to leave it.
- It does not prove intent. An oval of 0.5–0.6 mm is 1.1–1.2 mm across the diameter, easy to feel with calipers. The maker either did not check across several diameters, or meant it.

## How certain is the oval? (oval_certainty.py / .txt)
- **Method floor:** synthetic perfectly round jars with each scan's own noise, gaps and handle cut-outs give a false oval of 1–13 µm, pointing in random directions (steadiness 0.07–0.37).
- **Strong ovals: real and reproducible.**

  | jar (repeat scans) | radial oval µm | long axis from handle line | steadiness | k3/oval |
  |---|---|---|---|---|
  | UC5408A (3) | 586–637 | 87–91° | 0.88–0.91 | 0.07 |
  | UC15607 (3) | 544–645 | 102–105° | 0.93–1.00 | 0.18–0.23 |
  | UC4356 (3) | 898–1015 | 106–107° | 0.95–0.96 | 0.17–0.23 |
  | UC6226 (1) | 600 | 101° | 0.99 | 0.08 |

  - Size repeats within about 5–10% between scans; direction within about 1–4°.
  - The short axis runs through the handles: on UC5408A exactly, on the others turned 11–17° (the same-side bias seen in the dip).
  - The oval grows and shrinks with height (wide 25–75% range), roughly with the body's width.
- **Weak or not really an oval:**
  - UC4354 and UC15604: about 120 µm, but the direction wanders with height (0.3–0.4).
  - UC14996: the two scans disagree (123 vs 59 µm).
  - UC15626: the lopsided part is as big as the oval, so it is a one-sided bulge, not an ellipse.
  - UC15603 and UC15606: about 125–135 µm, with steady directions that repeat. These are real, but small.
- **UnchartedX Vase and Vase-5:** 11–14 µm. Above the method floor, but at the scanner level, so not resolved.
- **Limit of certainty:** repeat scans came from the same scanner and session. Evidence that a scanner bias is not the cause:
  - the direction is tied to the handles, not the scanner frame;
  - ovals differ between jars;
  - the inside oval points elsewhere;
  - the sphere gives only 3–8 µm.
