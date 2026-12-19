# Blended-switching (flat-curvature) test (18 Dec 2026): inconclusive

blend_test.py -> blend_test.txt. Fits to the median body outline with K = 2-4 settings:
- ARCS: constant-curvature pieces, instant switch;
- BLEND: pieces joined by curvature ramps, i.e. two generators mixed with weights summing to 1;
- SMOOTH: one smooth curvature curve.

The control is the jar's own smooth fit plus its own leftover shifted along the profile, so it has
exactly the jar's noise but no switching.

- On most jars the real outline and the control give the same ratios (within about 0.1): **no sign of
  flat-curvature stretches** beyond what a smooth curve plus noise produces.
- Real beats control by 0.15 or more only in a few cases: UC15606 (K = 3-4), Vase-5 (K = 3-4),
  UC15603 and UC4978 (K = 4).
- The control ratios themselves wander from 0.7 to 1.8 between K values. The fits have local minima,
  so differences of about 0.2 are within the method's own scatter.
- Where BLEND fits better than ARCS, the fitted ramps are long (0.3-0.6 of the outline): a smooth
  blend, which looks the same as one smooth curve.

Conclusion: the scans cannot show a switching mechanism, blended or not. Equally, they do not rule
one out: a blended switch with long ramps cannot be told apart from one smooth curve. UC15606 and
Vase-5 are the only weak candidates for discrete settings.
