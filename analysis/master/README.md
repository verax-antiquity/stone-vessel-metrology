# Master results table (18 Dec 2026)

`master_table.md` / `master_table.csv`, built by `master_table.py`. One row per jar, using the capture that covers the most height. Damage (chips and bumps) is masked throughout.

## Columns

| Column | What it means |
|---|---|
| body height analysed | the height range of the wall analysed (handle zones and rim/base excluded), not the full jar height |
| damaged % | share of the wall flagged as chips or bumps |
| oval | median 2-per-turn amplitude (µm) |
| dip | wall radius 25–45° from the handles minus at 70–90° (µm). Negative = narrower beside the handles. Blank = no handles in the grid |
| fine bumps | rms after removing the oval and a 5 mm high-pass in height (µm) |
| repeat match | correlation of the fine bumps between two captures of the jar (from `analysis/damage/masked_remainder.txt`). Real surface shape repeats; noise does not |
| handle level diff, handle ht ratio | only where neither handle is cut off by the scan (`analysis/family/lug_an.py`) |
| rim / base tilt | plane fit to the top or bottom 1 mm, tilt relative to the jar axis |
| Lz | how far up the jar one shape error runs (`analysis/machine/fingerprint.py`) |
| oval vs scanner limit | "at limit" if the oval is under 40 µm. The scanner pipeline alone gives about 7.5 µm on a 12.7 mm sphere, about 20–40 µm at jar size |

## Notes

- Material is listed only for the Petrie-0525 set; the 1225 index was not merged.
- The UnchartedX Vase-2 and Vase-3 are now included. Their large ovals (312 and 540 µm) are provisional: they are squat, about 116 × 80 mm, and the standard axis set-up failed on squat Petrie bowls. Re-check with stonevessel/bowl.py is pending.
- Material for the Petrie-1225 jars is not in their download metadata, and the UCL catalogue site could not be read automatically.

## Petrie-1225 materials (18 Dec 2026)
- From the scans' own QA files: UC41381 is quartz-rich diorite and UC6190 is anorthosite gneiss.
- UC15682, UC18648, UC19201, UC26282 and UC6347 are **unknown**. The UCL catalogue search can't be read by script or by web search.
- **UC18648 is in doubt.** Its number is close to the Harageh Middle Kingdom pottery jars UC18698/UC18699, so it may be pottery or a later vessel rather than a Naqada stone jar. Treat it with care in stone-jar comparisons until confirmed.

## Vase-2 / Vase-3 re-check with the bowl set-up (18 Dec 2026)
- **Vase-3:** with the bowl set-up the oval drops from 540 µm to **9 µm**, and out-of-round from 150 to 43 µm. The large oval was an axis error from the standard set-up. Vase-3 is at the scanner limit, like Vase, Vase-1 and Vase-5.
- **Vase-2: unresolved.** The bowl set-up's tilt search settled on a 15° tilt with a 1.7 mm fit error, which is a failed set-up. The standard set-up gives 312 µm, but the two set-ups disagree even on where the handles are (78°/249° against 146°/326°). Its numbers should not be used until it is looked at by hand. It may be a partial scan.
