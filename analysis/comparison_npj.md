# Comparison with Fomitchev-Zamilov 2025, npj Heritage Science 13:659 (doi 10.1038/s40494-025-02196-7)

## Their method
- **Scanning:** Keyence VL-500, 12 turntable positions, upright and upside down, stitched in the Keyence software. Checked against a Zeiss 1-inch sphere (diameter within 0.001").
- **Preparation:** handles 'punched out' by hand. The mesh is split into inner and outer surfaces. 100 z-slices per surface. Slices with an angular gap > π/4 are dropped.
- **Circle fit per slice:**
  - circularity Ω = rms of the fit;
  - concentricity Δ = offset of the fitted centre from the axis;
  - quality Q = mean Ω + mean Δ.
- **Axis:** Monte-Carlo/SQP search over tilt ±7.5° and rotation, minimising mean Q.
- **Classes:** 25 modern lathe-turned (Machined), 24 contemporary handmade (mostly Egyptian 'alabaster' tourist pieces), 19 Petrie predynastic. Unknowns are classified by log-normal class probabilities.
- **Data:** the Petrie scans (which we have). Other scans and the MATLAB code are available on request from the author (founder@maximus.energy).

## Their results
1. Machined vessels form a tight, separate cluster. Handmade and predynastic overlap; outer surfaces are statistically identical (p = 0.87).
2. **Predynastic pattern:**
   - outer surface: good concentricity, poor circularity;
   - inner surface: very good, near-machine circularity, but poor concentricity.
3. **Their reading:**
   - The outside was turned against grinding blocks, perhaps with a hand crank. Turning gives the good concentricity; the blocks give the poor circularity.
   - The inside was ground with boring bars or grinding heads (not a tube drill or one-piece auger). Each cut is round but shifted from the last as the tool was reset.
4. ME1 classified as predynastic-like (outer surface). The Moras collection: J1 and J5 modern, J2 and J4 predynastic.

## Where we agree (independently)
- **Bores rounder than outsides:** our 30–90 µm inside oval against 110–370 µm outside on the same slices matches their "inner near-machine circularity, outer poor circularity".
- **Bore centre off the outer centre:** our bore offset of about 1–2 mm matches their poor inner concentricity.
- **Petrie jars match modern hand work in roundness, not machining:** our replica check (RV1 about 100 µm, RV2 about 1 mm) brackets the Petrie jars (300–600 µm). This fits their handmade/predynastic overlap.

## What we add that they do not have
1. **What the poor outer circularity is made of.** Their Ω is one rms number. We split it into:
   - a clean oval, with symmetric halves (3–13% imbalance);
   - the handle dip: sunk from the base up to the handle, deepest at the widest part, usually heavier on the same turning side of both handles;
   - fine bumps of 20–40 µm, mostly at scan-noise level.
   - The dip fits their "grinding blocks" idea precisely: a block worked up and down under each handle, stopped by the handle, with the jar turned 180° between handles.
2. **Scanner and processing checks:**
   - Repeat scans of the same jars show which features are real (oval, dip, chips) and which are noise (most fine bumps).
   - Sphere oval 3–8 µm; scanner oval does not grow with size; ovals do not line up with the scanner frame; inside and outside ovals point in unrelated directions.
   - Problems found in the published files: scan 'banana bend', a flipped UC15626 file, Vase-2/3 axis issues.
3. **Damage masking:** chips found automatically and confirmed across repeat scans. They drop only damaged rim slices.
4. **The UnchartedX / private pieces:** we measured them at 11–40 µm (PV001 = our 'Vase', ArcSci agrees at 22 µm rms). That is far better than both Petrie and modern handmade, and better than ArcSci's CNC vases (54–64 µm). They do not analyse these pieces.
5. **Manufacturing-model tests on the profile:**
   - single conic or ellipse fits;
   - template versus mill-with-stops versus hand fingerprints;
   - no facet count;
   - no length unit.
6. **Inner surface:** we did not test their 'boring bar, not tube drill' claim directly. A step test in bore radius (UC15719 shows a step at 98 mm) and the wall map now running could.

## Possible tension
- They argue the outside was turned (good concentricity). Our fingerprint test favoured hand or template work with a correlation length of 4–28 mm rather than a lathe.
- Both can hold: turning against hand-held blocks gives a common axis but an uneven, block-shaped surface.
- Our oval being cleanly 2-fold and lined up with the handles suggests a deliberate two-sided step, which turning alone would not give.

## Data to request from the author
- The 25 Machined and 24 Handmade class scans.
- The Moras J1–J9 scans and R1/E4.
- The CNC (IV) CT scans shown on ArcSci.
- The MATLAB code.
