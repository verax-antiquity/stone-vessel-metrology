# Comparison with ArcSci (Stine Gerdes, arcsci.org), 18 Dec 2026

Source: PV001 report v01.20 (arcsci.org/pdf/PV001_v01.20.pdf, CC BY-NC-SA 4.0) and the catalogue pages.

## Their method
- **Alignment:**
  1. Circle-fit centres of thin slices give a first axis.
  2. Thousands of trial rotations are searched to make the folded 2D profile as narrow as possible.
  - The exterior is aligned on its own. The interior is checked both against the exterior's axis and on its own axis.
- **Circle fit:** Kanatani hyper least squares; RANSAC for coaxiality; handles excluded.
- **Circularity:** min/max radial band at sample slices cut perpendicular to the surface.
- **Precision score** = 1/MSD (units mm⁻²) of all vertices against a polynomial profile revolved about the axis. **Higher is better.**
  - Equivalent rms deviation = 1/sqrt(score).

## Scores as rms deviation from a perfect solid of revolution
| object | score | rms |
|---|---|---|
| Keyence 1-inch reference sphere | 43,943 | 4.8 µm |
| PV001 exterior (red granite, "in collection of Adam Young", source file "Vase 2.stl", Zeiss Metrotom CT) | 1980 | 22 µm |
| PV006 exterior | 621 | 40 µm |
| IV001/IV002 CNC exterior | 244 / 337 | 64 / 54 µm |
| RV003 replica (marble breccia) | 1.46 | 830 µm |
| MV010 Petrie calcite | 1.17 | 920 µm |

- PV001 slice circularity: ±67–158 µm band and 15–36 µm rms on the exterior; 28–39 µm rms on the interior.
- PV001 is 120 × 96 mm. Our UnchartedX "Vase" file (stored in inches, 4.7 × 3.8 in = 119 × 97 mm) looks like the same object.
  - We measured it at about 35 µm, so the two analyses agree.

## Where we agree
- The best private and UnchartedX pieces are at a few tens of µm, close to scanner level.
- The Petrie and replica pieces are worse by 10–40×.
- Their PV001 interior is somewhat less precise than its exterior.

## What we have that their reports do not (their own roadmap lists several of these as future work)
1. **Splitting the error into parts:** oval (2 lobes), handle dip, 4-lobe and fine bumps, each in µm (out-of-round budget). Their single rms mixes them.
   - Their roadmap lists "ellipsoids" and "residual patterns through subsequent slices" as not yet done.
2. **The handle dip:** sunk bands either side of the handles, from the base up to the handle, deepest at the widest part. Usually heavier on the same turning side of both handles (one set-up used twice?).
   - Their roadmap only plans aligning vessels by handle position.
3. **Repeat-scan tests on the same jars** (UC14996, UC15603/04/06/07, UC15626, UC4356, UC5408A):
   - showing which features repeat (oval, dip) and which are scan noise (most fine bumps);
   - finding the scan "banana bend" and the flipped UC15626 file.
4. **Scanner checks:**
   - reference sphere oval 3–8 µm;
   - no growth with size up to 32 mm;
   - ovals not lined up with the scanner frame across jars;
   - inside and outside ovals in unrelated directions.
   - The ovals are therefore in the stone.
5. **Damage masking** (chips and bumps found automatically; chip overlap confirmed between repeat scans).
   - Their roadmap lists "identification and marking of damaged parts" as to do.
6. **Bores rounder than outsides** on most Petrie jars (30–90 vs 110–370 µm). This fits a drilled bore and a separately shaped outside.
7. **Self-symmetry:** strong ovals are clean ellipses (halves equal within 3–13%), not sag-type egg shapes.
8. **Manufacturing-model tests:** template / mill-with-stops / hand fingerprints; search for a preferred number of facets (none found); check for a measuring unit (none found).

## Not yet compared
- The npj Heritage Science 2025 paper (Fomitchev-Zamilov): nature.com redirects to a login, so it was not read.
