# P6 arc-knob machine, first design: steered trolley (21 Dec 2026)
Script steer_sim.py, results steer_sim.txt.

**Design.** A small three-wheeled trolley runs on a 4:1 drawing board and a pantograph copies its track to the jar.
- Its steering angle sets the curvature, so each arc's **radius knob is a steering setting**.
- A programme drum, turned by an odometer wheel, holds one cam step per arc. The step's height is the steering setting and its length is the arc's length (the **length knob**).
- Every cam step has the same ramp, so the steering eases from one setting to the next over the same distance. That is the machine's built-in blend, matching the one shared easing knob in the fit.
- This is a mechanical integrator: it builds the curve by adding up turning, like dead reckoning.

**Result: it fails, because errors add up.** Jar error, rms / max µm, wheelbase 40 mm on the board:

| | ideal settings | steering 0.1°, length 0.2 mm | steering 0.25°, length 0.5 mm |
|---|---|---|---|
| PV001 | 60 / 285 | 515 / 1243 | 1287 / 2843 |
| Vase-2 | 44 / 194 | 210 / 690 | 507 / 1569 |
| Vase-3 | 53 / 191 | 169 / 513 | 405 / 1096 |
| Vase-5 | 24 / 140 | 366 / 881 | 920 / 2061 |

- A small steering error tilts every later arc, so the error grows along the outline.
- The tight neck and lip bends need steering at 79–88°, where the setting is extremely sensitive (curvature goes as tan of the angle).
- Wheel slip of 0.1–0.2% adds little next to the steering error.

**Lesson:** an arc-knob machine must place each arc **absolutely**, from fixed reference points, not by adding up turning. Integrating machines (tide predictors, odometers) work because their errors do not compound like this.

**Next design (P6b):** each arc = a radius arm whose pivot position and length are set on a board (three knobs per arc), with automatic hand-over to the next arm. Errors then stay local, as in P1 (12 µm). Open question: what in such a machine would give the 2–5 mm easing.

# P6b fixed-pivot arc-knob machine (21 Dec 2026)
Script pivot_sim.py, results pivot_sim.txt and pivot_sim.json.

**Design.** Each arc is an arm swinging on its own pivot. Its knobs are the pivot's position (r, z) on the 4:1 board and the arm's length, so 3 per arc. The tool passes from one arm to the next at set heights, on a hand-over lever whose easing length was a free setting. Every arc is placed from its own pivot, so an error stays in its arc.

| Vessel | Arms (knobs) | Perfect | Board error 0.05 mm | 0.1 mm | 0.2 mm |
|---|---|---|---|---|---|
| PV001 | 10 (30) | 68 / 353 | 70 / 354 | 77 / 360 | 97 / 389 |
| Vase-2 | 8 (24) | 48 / 170 | 51 / 186 | 60 / 202 | 84 / 241 |
| Vase-3 | 8 (24) | 58 / 259 | 61 / 261 | 68 / 264 | 90 / 282 |
| Vase-5 | 8 (24) | 24 / 155 | 29 / 162 | 41 / 173 | 70 / 211 |

Errors are jar rms / max µm, averaged over 10 simulated builds.

- **Errors stay local, as intended.** With pivots and arms set to 0.1 mm on the 4:1 board, the jar is 41–77 µm rms, against 170–1300 µm for the trolley.
- **The fitted easing came out at about zero.** Sharp hand-overs are enough, and the 2–5 mm easing from the knob test was mostly a fitting artefact (see the correction in ../knobs/FINDINGS.md).
- **This is P1 (radius bars) made automatic:** the hand-over happens at a height stop, not by resetting a bar by hand. The worst points are at PV001's lip and the necks, where several short, tight arcs meet.
