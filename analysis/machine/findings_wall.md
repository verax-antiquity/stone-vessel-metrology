# Wall-thickness maps (Dec 2026)

Wall thickness in 5-degree bins on 1 mm slices (wallmap.py), summarised by
wall_an.py -> wall_an.txt. UC4356 and Vase-1 had too little inside coverage.

| group | 1-per-turn wall variation (bore off-centre) | thin side stays at same angle up the jar? |
|---|---|---|
| Petrie (8 jars) | 0.24 - 1.7 mm | yes in most (steadiness 0.99-1.00); UC5607 0.12, UC6226 0.75 |
| UnchartedX Vase / Vase-5 | 0.03 / 0.05 mm | no (0.11 / 0.60) - just noise |

- Petrie jars: the bore is a straight hole on its own axis, slightly off and/or
  tilted from the outside axis, so one side is thinner all the way up. That is
  what you get when the outside and the inside are made in separate set-ups
  (e.g. outside shaped, then a drill/boring bar run down a separately set axis).
  Agrees with npj (inner good circularity, poor concentricity).
- UnchartedX vases: wall is even around to ~30-50 um, no preferred thin side;
  inside and outside share one axis, as in a single lathe set-up.
- Wall thickness up the jar varies a lot in both groups (shoulder/base thicker),
  so even walls around, not up, is the discriminating feature.
