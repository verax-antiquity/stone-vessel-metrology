# Finding: the "bent axis" in the jar scans is scan error

December 2026. Scripts and data: `analysis/bends/`. Full numbers: `analysis/findings_template_falsify.md`.

## Question
If the jars were worked in stages (re-clamped and re-centred as the work moved down the jar),
the axis of the finished jar should not be one straight line. It might step, zig-zag or bow.
Do the scans show this?

## Method
1. Slice each jar every 0.25 mm up its height. Fit a circle to the outside wall in each slice
   (handles left out). The circle centres make a "centre line" up the jar.
2. Fit the best straight axis through those centres and remove it. A straight but tilted
   axis is just how the jar sat in the scanner, so it means nothing. (An earlier version of
   this analysis made exactly that mistake and reported 1-4 mm drift on the UnchartedX vases.
   That was retracted. Dial gauges on the real vases had shown no wobble.)
3. What is left is the bend: how far the centre line wanders off a straight axis.
4. Controls: perfect computer-made copies of real jars (true to one axis), given scanner-like
   noise and the real scans' own gaps, run through exactly the same steps.

## Results
- Perfect copies show 0-46 um of bend. That is the noise floor of the method.
- Most real jars show 10-130 um. UC15658 shows 226 um and UC6347 115 um.
- The UnchartedX Vase shows 10 um and Vase-5 27 um: true to one axis.
- The bends are mostly simple bows (a gentle C-shape) lying roughly in one plane.

## The decisive test: jars scanned twice
Four Petrie jars were scanned in two separate sessions (UC14996, UC15603, UC15604, UC15606).
The two scans were placed in the same frame: height matched on the radius profile, and
rotation matched on the jar's own slight out-of-roundness (which does repeat between scans).

| Jar | Bow size, scan 1 / scan 2 | Bow direction match (+1 same, -1 opposite) |
|---|---|---|
| UC14996 | 23 / 26 um | +0.16 |
| UC15603 | 52 / 38 um | -0.25 |
| UC15604 | 73 / 71 um | -0.90 (opposite) |
| UC15606 | 32 / 38 um | +0.22 |

(Corrected: the first version lined the scans up by a rotation fitted to the out-of-round pattern,
which picked 184 deg and 69 deg for UC15603 and UC15604. The later, finer out-of-round analysis
showed the published hi and lo files already share one frame, to within 0-6 deg. The table uses
that frame. The conclusion is unchanged.)

The size of the bow repeats, but its direction does not. A real bend in the stone would point the
same way every time it is scanned. So these bows come from the scanning: most likely the
scanner's stitching of its separate views, which leaves a bow of about 20-70 um in a random
direction.

Jars from the same scanner were also no more alike in bend shape than jars from different
scanners, so this is not a fixed fingerprint of one machine. It is a random error each session.

## What this means
- These scans cannot see whether the jar's axis is bent at the 20-100 um level.
- They give no support for re-centring in stages, and none against it.
- Tool or arm flex during cutting would not show here either. With the jar turned under the
  tool, any flex is copied all the way round and shows as profile shape (for example a slightly
  wider middle), not as a bent axis.
- UC15658 (226 um) and UC6347 (115 um) are above the levels seen so far, but neither has a second
  scan. Treat them as unconfirmed.
- What does repeat between scans is the jar's out-of-roundness pattern and the small differences
  between the profiles of its sides. That is where real evidence of manufacture can be found.

## Falsification with the native Keyence files (Dec 2026)
Raw single views vs stitched mesh, bow of the 1-per-turn (centre) term up the jar (`analysis/native/views_bend.py`):
UC5408A-lo 4 um, UC5607-lo 8, UC15606-lo 14, UC6226-lo 38. Stitching adds at most about 5-40 um of bend.
With the random directions between repeat captures, the bend is a scanner effect already present in single views,
not a real bend. Definitive test: rescan a jar inverted. A real bend moves with the jar, and a scanner bend does not.
(The script's "fused-mesh bow" column uses a rough axis and is not comparable to the pipeline numbers, so ignore it.)

### UC15585 tilted (30 deg) vs upright capture - not usable (Dec 2026)
This should have been the flip test (`analysis/bends/pairdir_tilt.py/.txt`), but the two captures share only about 15 mm of height
(upright z 30-76 mm, tilted z 7.5-38 mm). The profile step also keeps only 11 to 31 usable meridians, and the
"bends" come out at 3 mm, which means the axis fit failed rather than anything real. Native raw-vs-fused bow:
45 um (upright) and 54 um (tilted), at the noise level of that test. No conclusion either way. The flip test still needs a
proper rescan of a jar inverted.
