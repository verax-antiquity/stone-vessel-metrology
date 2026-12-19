# Slicing-direction check (Dec 2026)

Flat (z-plane) slices measure error radially. On a sloped shoulder the error
along the surface normal is smaller by cos(slope). slicing_check.py corrects
every slice of the out-of-round grids (results: slicing_check.txt).

- Whole-body oval: correction lowers values by about 2-10% on typical jars
  (shoulders 35-45 deg). Rankings unchanged.
- Shoulders only: 10-30% lower on most Petrie jars; up to ~50% on very
  flat-shouldered shapes (UC15581, RV2, Vase-2/3, slopes 70-77 deg).
- UnchartedX Vase / Vase-5 stay at 8-16 um after correction.
- Petrie ovals stay at 100-600+ um.

Conclusion: z-slicing slightly overstates errors on steep shoulders, but it
changes none of our conclusions. The Petrie vs UnchartedX gap (x10-50) is far
larger than this effect. For a published figure, quote normal-corrected
shoulder values.
