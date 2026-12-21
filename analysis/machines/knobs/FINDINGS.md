# Feature-knob test: how few settings make each outline? (21 Dec 2026)
Script knob_test.py, results knob_test.txt and knob_test.json. Errors are rms / max µm over the whole outline (foot to rim, lip included).

**Arc knobs (the user's idea).** The outline is K arcs in a row, each with a radius knob and a length knob.
- *Sharp:* curvature jumps at each join.
- *1 blend:* the machine eases from one arc to the next over a set distance, with one shared blend knob.
- *Blend per join:* a separate blend knob for each join.

**Batten knobs.** A strip through N feature points plus two end slopes.

| Vessel | 8 arcs sharp (16 knobs) | 8 arcs + 1 blend (17) | 10 arcs + 1 blend (21) | batten 8 points (18) | batten 12 points (26) |
|---|---|---|---|---|---|
| PV001 | 446 / 2349 | 120 / 313 | 57 / 285 | 726 / 4219 | 102 / 404 |
| Vase-2 | 561 / 2644 | 44 / 194 | 31 / 129 | 210 / 1598 | 162 / 1743 |
| Vase-3 | 224 / 1431 | 53 / 190 | 32 / 112 | 133 / 996 | 84 / 1104 |
| Vase-5 | 33 / 103 | 24 / 150 | 19 / 146 | 42 / 130 | 22 / 91 |
| Vase-1 | 688 / 1859 | 556 / 1885 | 502 / 1189 | 588 / 1748 | 449 / 1273 |

**Correction (21 Dec 2026, from pivot_sim.py).** The "sharp" column above is mostly a fitting failure. Started from the blended fit, a sharp-join arc chain with the same number of arcs reaches PV001 68, Vase-2 48, Vase-3 58 and Vase-5 24 µm. That is only about 10% worse than with easing. So the easing is a small refinement, not the main effect, and the claim that the small arcs are joins is **not established**. What stands: **8–10 arcs (16–21 knobs) describe these outlines to 24–68 µm.**

Findings (first version, read with the correction above):
- **Arcs plus easing win.** With one blend knob, 8–10 arcs (17–21 knobs) reach 19–57 µm on PV001, Vase-2, -3 and -5. The same arcs with sharp joins are 3–10× worse, and a batten with a similar number of knobs is worse too.
- **The small arcs in earlier 14-arc fits are mostly the machine's joins, not separate settings**, as the user suspected. A single easing length absorbs them. The fitted easing is 2–5 mm (Vase-5 1.8, Vase-3 3.9, Vase-2 4.0, PV001 5.1).
- **Fitted settings** (radius / length mm; negative = concave; from knob_test.json):
  - PV001, 10 arcs: −6/5, 123/24, 67/16, 71/25, 154/15, 59/10, 157/25, −2/4, 2/8, −4/6 (body arcs 59–157 mm, then a tight neck and lip).
  - Vase-2, 8 arcs: 96/26, 32/39, 23/6, **512/6 (nearly straight)**, 32/33, −2/5, 17/8, 1/10.
  - Vase-3, 8 arcs: 111/18, 53/17, 27/25, 22/15, 105/29, −2/4, 6/6, 0/6.
  - Vase-5, 8 arcs: 21/3, 121/43, 129/21, 84/19, 111/16, 45/25, −1/1, 41/7.
  - A "straight neck" is simply a knob turned to a very large radius (Vase-2's 512 mm), as the user expected. PV001 needs more arcs at the top (a flared lip), as expected.
- **Vase-1 fails** at any small knob count (≥0.5 mm), because of its seven ribs, which are a separate set-up.
- Caveat: the search is not fully converged. Some sharp-join results get worse with more arcs, which means the fit sometimes gets stuck. The blended results are the more reliable trend.

**Sharpest body bends** (smoothed, excluding foot and lip). These are candidates for the "nasty angle change" the user remembered:
- Vase-2: 80% of height, radius 19 mm.
- Vase-1: 78%, radius 4.5 mm, probably a rib.
- PV001: 70%, 40 mm.
- Vase-5: 60%, 24 mm.
- Vase-3: 57%, 12.5 mm.

Vase-2's sits where an arc of 32 mm runs into a short 23 mm arc and then a nearly straight piece, which looks like a hard switch between settings. **TODO:** confirm against the user's memory.

**Meaning for the machine.** About 8–10 arc knobs (a radius and a length each) plus one easing knob describe these outlines to near scanner level. The knobs carry an operator's design choices (bulge, shoulder, neck, lip), not a drawing. The easing is a property of the machine, for example a follower of finite size or a springy arm, not a setting.
