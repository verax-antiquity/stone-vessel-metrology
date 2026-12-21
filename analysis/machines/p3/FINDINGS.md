# P3: wrapping-band machine fitted to PV001 (20 Dec 2026)

**Idea.** A copper band fixed at one end, with the tool on the other end, is swung while pulled tight. It wraps
onto a row of pegs. Each time it touches a new peg, the arc switches to a smaller radius about that peg. Swinging
back unwraps it. Each new arc starts tangent to the last one (the linked-bar rule), so the joins are smooth by
construction and nobody changes a setting mid-pass.

**Fit** (`wrap_fit.py`). PV001's whole outline, foot to rim (136 mm), fitted as a chain of arcs, each tangent to
the next:

| Arcs | rms (µm) | max (µm) | side switches | band set-ups needed |
|---|---|---|---|---|
| 12 | 67 | 384 | 4 | 7 |
| 14 | 19 | 95 | 4 | 9 |
| 16 | 18 | 95 | 4 | 9 |
| **18** | **8** | **43** | **4** | **9** |
| 20 | 6 | 31 | 4 | 9 |
| 24 | 6 | 32 | 4 | 9 |

- **Side switches** are where the bend changes direction (foot, neck, lip). There the band moves to the other
  peg row.
- **Band set-ups** count the stretches where the radius only grows or only shrinks. One band hook-up can cut one
  such stretch. The tangent rule holds at every join, set-ups included.
- For comparison, P1's 12 independent bars give 12 µm, but with join gaps (median 51 µm) and kinks (median 1.7°).
  P3's joins have no gaps and no kinks.

**Catch.** The body's radii go up and down: 130, 94, 65, 79, 58, 95, 153, 49, 128 mm (18-arc fit). A single band
can't do that in one sweep. Forcing one band direction per bend (`wrap_strict.py`) drives the error to about
150 µm. That optimiser search may be incomplete, but the free fit already shows the radii are not monotone. So P3
needs about 9 hook-ups per meridian: 4 for the bends plus about 5 in the body.

**18-arc settings (radius mm, length along outline mm, starting height):** 2.3/1.8 (foot),
−3.1/2.4, −32.2/3.5, 130.3/17.4, 93.6/7.3, 64.9/15.0, 78.6/10.0, 58.1/6.8, 95.2/9.0, 152.6/12.9, 48.8/6.1,
127.7/20.0, −107.8/7.9 (neck), −1.6/2.6, 10.7/3.6, 2.7/2.8, 1.1/1.5, 57.3/5.7 (rim). A negative radius means the
curve bends the other way, cut from the other peg row.

**Verdict.**
- P3 does switch curves on its own within each stretch.
- It reaches the UnchartedX range: 8 µm with 18 arcs, with perfectly smooth joins.
- The program is just peg positions plus about 9 hook-ups per meridian.
- That is fewer adjustments than P1's 19 independent bar settings.
- But a fully automatic, single-hook-up version cannot cut PV001's body: its curvature wobbles.

## P3b: making it fully automatic (rolling bar with seats), 20 Dec 2026 (`rolling_bar.py`, `p3b_rolling_bar.html`)

**Key fact.** A chain of arcs where each starts tangent to the last is exactly the path of a point on a rigid bar
that pivots on one peg, then the next. At every join the tool and both arc centres lie on one line, the shared
normal. The bar can therefore hand over from peg to peg with no re-hooking. Check: in the simulation the active
peg stays on the bar line to 0.00 µm.

**Each peg touches the bar at one fixed spot only**, at the distance R_j from the tool. So the "bar" can be a
rigid spine with a small seat for each peg.
- Bar length: 266 mm (from 111 mm on one side of the tool to 156 mm on the other).
- Clashes: a straight full bar would be crossed by other pegs 27 times. With seats only, 4 conflicts remain.
- Fix: put the pegs in 2 depth layers. A short peg passes under a deep seat.

**One-way latches stand in for the hook-ups.**
- At 8 pegs (2, 6, 7, 8, 10, 11, 14, 17) the seat has to arrive from one side and leave on the other: the bar
  "rolls over" the peg. Those are the band's old re-hook points.
- Each of those seats is a hinged catch, like a door latch or ratchet pawl: the peg pushes in from one side, the
  bar pivots on it, and it leaves through the other side.
- The other 10 seats are simple open hooks.
- This is the "cam" part. It is passive: it is tripped by the bar's own motion, not by a separate driven cam.

**Result.** The same 18 arcs (8 µm rms) are cut in one continuous pass per meridian. The operator, or a weight,
only moves the tool down the jar. Programme = peg positions + seat positions + which seats are latches. Not yet
checked: the forces needed to keep the bar seated, and whether the latches wear in.

**Open objection (user, 20 Dec 2026):** after the bar has pivoted on a peg it must pass through that peg's
position again as it swings on. The seat-only bar, the 2 depth layers and the 8 one-way latches are meant to
deal with this, but it was not shown convincingly. Treat P3b as unproven. P3 (band with 9 re-hooks) is the
version to use in the paper.
