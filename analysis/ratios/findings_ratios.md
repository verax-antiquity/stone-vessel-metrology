# Design-ratio test (42 jars, Dec 2026)

Each proportion was compared to 19 "neat" targets (pi/4, sqrt2, phi, 1/2, 2/3 ...)
and to a random (log-uniform) null. Full table: ratio_test.txt.

| ratio | p (closer than chance) |
|---|---|
| height / width | 0.32 |
| widest-point height / height | 0.97 |
| rim / width | 0.03 (not significant after 7 tests; ~0.2 corrected) |
| neck / width | 0.06 |
| foot / width | 0.34 |
| **handle height / height** | **<0.01** (7% off vs 20% by chance) |
| rim / foot | 0.09 |
| golden ratio (phi family) | 4% hits vs 5% chance, p 0.83 |

Reading: no pi or phi design. Handles sit at simple fractions of height
(mostly 2/3 to 3/4), which fits marking out with a folded string or rod.
Rim/neck widths may lean toward simple fractions of the body width; weak.
UnchartedX vases behave like the Petrie ones here.

## CORRECTION (Dec 2026): handle height is not significant
`ratio_correct.py/.txt`. Holm-corrected across 8 tests, the original p values leave only handle_z/H. But the original
null drew ratios evenly over each ratio's whole range (0.11-0.92 for handles), and simple targets are dense at 0.6-0.85
where handles cluster. Using a null that keeps the cluster (real values smeared by 3/5/8% in log) gives handle_z/H
p 0.27-0.42 (mean distance) and 0.36-0.42 (median). No ratio is significant. **No design-fraction rule is shown;
handles just sit 60-85% up.**
