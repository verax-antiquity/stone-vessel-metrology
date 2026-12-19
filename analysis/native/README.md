# Native Keyence files (Petrie-0525 native archive part 3/6), 18 Dec 2026

Contents (SHA-256 verified): UC5408A lo + hi, UC15585 lo + lo-30deg, UC15606 lo + hi, UC5607 lo, UC6226 lo.
The data files are not committed (size, licence); scripts are.

## Format (now read with the vld2-reader package; vld2_compat.py adapts it)
'KEYENCE VLANALYZER' header, BMP thumbnail, one zstd frame of .NET DataContract XML (about 56 MB for
UC5408A-lo). It holds:
- the fused mesh (Vertex: xyz + normal; Index);
- per-vertex Intensity, footprint "Radius" (0.10-0.42 mm) and a Status flag byte;
- six 1024 x 1024 16-bit depth PNGs, BC6H textures;
- camera intrinsics and the six view alignments (turntable at 60 deg steps, camera at 45 deg).

## 1. No extra resolution
The native mesh is **identical** to the published STL (all 171,094 UC5408A-lo vertices match exactly).
The published meshes are not downsampled. Fine surface detail cannot be improved from these files.

## 2. Stitching is not making the oval (turntable.py)
- Each capture's six views are aligned with refined per-view matrices.
- Steps are 59.92-60.06 deg, about one axis steady to 0.002-0.02 deg.
- Fitting a perfect turntable gives each view's misfit:

| capture | view misfit from perfect turntable | oval |
|---|---|---|
| UC5408A-lo | 85-317 um | 637 um |
| UC5408A-hi | 7-20 um | 586 um |
| UC15606-lo | 4-7 um | 131 um |
| UC15606-hi | 8-34 um | 137 um |
| UC6226-lo | 31-149 um | 602 um |
| UC5607-lo | 18-63 um | 397 um |

UC5408A's two captures had very different registration behaviour, one near-perfect, yet give the same
oval in size and direction. UC15606-lo has a near-perfect turntable and still shows its oval. The oval
does not come from view stitching.

## 3. The dip is measured surface, not flagged or filled data (status_map.py -> status_map.txt)
Share of points with a non-zero status flag on the outer wall:

| capture | dip zone (25-55 deg from handle) | reference (70-110 deg) | at handle (<20 deg) |
|---|---|---|---|
| UC5408A-lo | 14.6% | 14.2% | 18.8% |
| UC5408A-hi | 22.6% | 22.7% | 29.4% |
| UC6226-lo | 11.3% | 12.0% | 14.9% |
| UC5607-lo | 7.3% | 6.8% | 12.7% |

The dip zone is flagged no more than the reference zone. Only the handles themselves (occlusion) carry
more flags. The point footprint is the same in dip and reference zones. Flag meanings are not
documented; bit 128 is the most common in every zone.

## 4. Raw single views contain the oval (views.py, views_pooled.py -> views_pooled.txt)
Depth images decoded:
- six 16-bit 1024 px images per capture, one per turntable view, showing the whole scene (turntable,
  jar, background) at half the stored intrinsics' 2048 px;
- about 15.4 um per count, image offset about +18 px vertically and -0.5 px horizontally from the
  stored intrinsics;
- face-on pixels agree with the fused mesh to about 50-100 um rms (random pixel noise).

Test: residual (raw view minus fused mesh) on camera-facing surface, pooled from all six views round
the jar, with a free constant offset per view. If stitching had made the oval, the raw views would
disagree with the fused mesh by an oval pattern of the oval's own size.

| capture | view registration (rms per pixel) | 2-per-turn disagreement raw vs fused | oval in main pipeline |
|---|---|---|---|
| UC5408A-lo | 49-68 um, all six views | **5 um** (2-8) | 637 um |
| UC15606-lo | 45-49 um, all six views | **3 um** (2-15) | 131 um |
| UC5607-lo | 56-99 um, all six views | **21 um** (2-40) | 397 um |
| UC6226-lo | 53-59 um on 2 views, 190-340 on 4 | 55 um (13-123) | 602 um |
| UC5408A-hi | about 345 um on all views | not usable | 586 um |

The "fused oval" printed in views_pooled.txt uses a rough axis made for this test only and is not
comparable to the main pipeline. The disagreement column does not depend on the axis.

Reading: on the three well-registered captures, every raw view already holds the oval. The
fused mesh adds at most 3-21 um of 2-per-turn shape, against ovals of 131-637 um. So **the oval is in
the scanner's raw views, not made by stitching**. The hi-resolution capture's depth images did not
register with this method; their intrinsics probably differ from the stored low-camera values.
