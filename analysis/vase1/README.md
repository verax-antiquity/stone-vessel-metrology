# Vase-1 outline feature: a set of horizontal ribs (18 Dec 2026)

ridge.py -> ridge.txt. Mean radius up the jar (handle zones excluded) minus a 15 mm smooth curve.

- The outline is not one smooth curve. It carries **7 rounded horizontal ribs** (and the grooves between
  them), from 20 to 128 mm above the base (jar height 146 mm). There is a deeper groove at the foot
  (7 mm) and at the neck (137 mm).
- Rib height about 0.9-1.9 mm, width 4.5-7 mm at half height; grooves 0.4-0.85 mm deep.
- Pitch 17.5, 19.3, 20.0, 18.0, 17.4 and 16.0 mm (mean 18 mm, tightening slightly toward the neck): even,
  but not machine-exact.
- **Each rib is the same all the way round:** present at 100% of angles, spread 33-76 um on the body
  ribs (up to about 200 um near the neck). The jar's own oval is about 23-35 um.

Reading: concentric rings that keep their height to about 50 um all round need steady rotation about
a fixed axis, with a shaped tool or template moved in steps up the profile. That is a turning
signature (lathe, or a template swept on a fixed axis), not vertical working. It agrees with the rest
of the UnchartedX evidence. Vertical passes would struggle to keep a 1 mm rib level to 50 um round the
jar.

## Further checks (19 Dec 2026): are the ribs lathed?
The user confirms the ripples are a visible decorative feature, so they are real and not scan seams.
- **Other UnchartedX vases** (`ridge_others.txt`): none has narrow 4-7 mm ribs. Their "ridges" are 25-40 mm wide,
  which is curvature left over from smoothing (Vase-2 and Vase-3 also have broken frames there). So this isn't a
  general scanner pattern.
- **Rib planes** (`rib_tilt.py/.txt`): all 8 ribs lie in parallel planes tilted 0.25-0.77 deg (mean about 0.45) from the
  body's fitted axis, rising toward 277-311 deg. The peak height also wanders up and down by 0.2-0.5 mm rms round each rib.
- **Rim** (`rim_plane.txt`): tilted 0.43 deg toward 298 deg, parallel to the ribs. The base is nearly square (0.11 deg).
- **Scanner frame:** the raw scan's z axis sits 0.485 deg from the body axis, toward 302 deg. That is the same
  direction as the ribs and rim. The scan was probably levelled by its publisher on the rim, so this doesn't mean
  the ribs are scanner-made.

**Reading:**
- Ribs and rim share one plane family, tilted about 0.45 deg to the body's own axis, which is about 0.55 mm rise
  across the 70 mm width.
- On a lathe, ribs cut in the same chucking as the body would be square to it (within about 0.05 deg) and would
  not wander 0.2-0.5 mm.
- So the ribs and rim were most likely made **in a separate set-up from the body**: re-mounted slightly tilted,
  or done with a guided but not fixed-axis tool.
- The ribs are uniform radially to about 50 um, so rotation was involved, but "the whole vase was lathed in one
  go" isn't supported.
- Caveats:
  - The body axis comes from a fit, and a 0.45 deg bias in it can't be fully excluded.
  - Rib peak positions on 1 mm-high, 5 mm-wide rounded ribs carry roughly 0.1 mm of measurement scatter.
