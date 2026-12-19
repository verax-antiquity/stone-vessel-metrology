# Handles in detail (18 Dec 2026)

Scripts: `stonevessel/lugs.py` (one scan at a time) and `lug_an.py`. Output: `lug_an.txt`.

## Method

For each handle I took a fan of 41 meridians across it, 1° apart, and the outline every 0.25 mm in height.
- **The handle:** the connected area that stands more than 1 mm proud of the body.
- **Measured:** its height (weighted centre, peak, top and bottom), how far it stands out, and its width.
- **Truncation flag:** set when the handle runs into the end of the scan, a gap in the scan, or the edge of the fan. A flagged handle's height can't be trusted.

## The 5–10 mm height differences were mostly measurement error

| Group | Median height difference between the two handles |
|---|---|
| All 36 scans | 1.4 mm |
| 15 scans with neither handle truncated | 0.8 mm (bottom edges 0.8, top edges 1.8) |

**Level to within about 1 mm, every capture agrees:**

| Jar | Difference |
|---|---|
| UC5408A | 0.0–0.2 mm |
| UC4978 | 0.2 mm |
| Vase-5 | 0.5 mm |
| UC6226 | 0.6 mm |
| UC5607 | 0.8 mm |
| UC15606 | 0.9 mm |
| UC6192 | 1.2 mm |
| UC15682 | 0.4 mm |

**Real offsets, the same in every capture:**

| Jar | Difference |
|---|---|
| UC15607 | 2.7–3.4 mm (3 captures) |
| UC4356 | 2.5–2.9 mm (3 captures) |
| UC15629 | 4.6 mm (one capture, not truncated) |

**Large differences that are not real:**
- UC15603-lo (20 mm), UC15626-hi (19.6 mm), UC15581, Vase-2 and Vase-3: truncated handles or partial scans.
- UC4354 (14 mm in all 3 captures): one "handle" is a thin band about 1 mm tall, wider than the fan. That is a neck or rim feature picked up as a handle, so this needs a manual look.

## Handle height as a fraction of jar height

This uses one scan per jar, only scans whose handles are not truncated. One scan that was stored upside down is flipped (marked * in `lug_an.txt`).

| Jar | Handle centre (fraction of height) |
|---|---|
| UC6192 | 0.58 |
| UC5408A | 0.65 |
| UC15629 | 0.66 |
| UC6226 | 0.68 |
| UC4978 | 0.68 |
| UC4356 | 0.72 |
| UC15607 | 0.77 |
| Vase-5 | 0.80 |
| UC5607 | 0.82 |
| UC15682 | 0.85 |

Mean 0.72, sd 0.08 (n 10).

- **No single rule.** The ratios spread from about 0.58 to 0.85. The shouldered "family" jars (UC4356, UC4978, UC6226) sit together at 0.68–0.72, near 2/3. Taller-necked forms sit at 0.8 and above.
- **Caveat:** many scans are shorter than the catalogue height (for example UC4356 126 mm against 152 mm, UC6226 82 mm against 96 mm). Where the missing part is (base or rim) is unknown, so these ratios can be off by up to about 0.1.

## Reading

- Two handles on one jar are normally level to within about 1 mm. Hand marking-out can do that: measure down from the rim with dividers, or scribe a line while turning.
- The few real 3 mm offsets (UC15607, UC4356) fit a handle that was worked or re-cut separately.
