
## Batten + corner blocks, 21 Dec 2026
Script: batten_blocks.py, results in batten_blocks.txt. Where the outline bends tighter than the strip can take (radius < Rmin), a fixed carved block (one circular arc) gives the shape. The strip runs onto each block tangentially, through pegs every 4 mm. Strip thickness on a 4:1 pantograph is t = 8·strain·Rmin: Rmin 5 mm means a 0.32 mm wood or 0.12 mm bronze strip; Rmin 10 mm means 0.64 mm wood.

| Vessel | Rmin 5 mm | Rmin 10 mm |
|---|---|---|
| PV001 | 20 / 161 µm, 4 blocks | 32 / 214, 4 |
| Vase-1 | 40 / 120, 5 | 41 / 149, 25 |
| Vase-2 | 22 / 120, 4 | 28 / 185, 6 |
| Vase-3 | 27 / 125, 2 | 48 / 308, 6 |
| Vase-5 | 30 / 188, 2 | 23 / 153, 3 |

- With a thin strip (Rmin 5 mm) **2–5 blocks fix the lip, neck and foot**, giving 20–40 µm rms on every vessel, Vase-1 included. That is as good as the 12–16 disc machine and much easier to set: pegs go on the drawing, plus a few corner pieces.
- Thicker strips (Rmin ≥ 15 mm) need many blocks, because the body radii themselves are only 20–60 mm. The worst points, 120–190 µm, sit where strip meets block, where the join is smooth in slope but not in curvature.
- **Verdict: workable.** It needs a strip of about 0.3 mm on a 4:1 pantograph. The most intuitive programmable option found so far.
- Handles (Vase-5): a second, orange lane on the same board takes over above z 82 mm at handle angles. It has 17 pegs and 7 blocks and fits 36 µm rms, 113 µm max. Animation: batten_machine.html.
