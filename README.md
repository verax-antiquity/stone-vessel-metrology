# stone-vessel-metrology

[![DOI](https://zenodo.org/badge/DOI/10.5281/zenodo.25421296.svg)](https://doi.org/10.5281/zenodo.25421296)

Every GitHub release is archived on Zenodo. Cite all versions as [doi:10.5281/zenodo.25421296](https://doi.org/10.5281/zenodo.25421296); v1.0.0 is [doi:10.5281/zenodo.25421297](https://doi.org/10.5281/zenodo.25421297).
All records are in the [Verax Antiquity community](https://zenodo.org/communities/verax-antiquity).

Code and results behind four papers (three preprints and one draft) by C. J. Tyrie (Verax Antiquity,
ORCID [0009-0003-9218-1573](https://orcid.org/0009-0003-9218-1573)) on 3D scans of ancient
Egyptian stone vessels:

1. **Scanner limits** ([doi:10.5281/zenodo.25420447](https://doi.org/10.5281/zenodo.25420447)): how much of a vessel's measured out-of-roundness the scanner and processing produce.
2. **Petrie Museum vessels** ([doi:10.5281/zenodo.25420455](https://doi.org/10.5281/zenodo.25420455)): signs that they were worked vertically, with passes around the body, rather than turned on a lathe.
3. **The vessels shown by UnchartedX** ([doi:10.5281/zenodo.25420458](https://doi.org/10.5281/zenodo.25420458)), compared with the Petrie vessels and with modern handmade, machined and replica vessels.
4. **No Turing machine required** (draft, `papers/paper4_no_turing_machine.md`): simulated analogue machines (index plate and lap, batten and pantograph, cam discs, arc knobs) that reach the measured precision without a stored-program controller, with a full loss chain from settings to stone. Code in `analysis/machines/`, `analysis/wholeprofile/` and `analysis/analog/`.

The paper texts are in `papers/`. Build the PDFs with `papers/build.sh`, which needs pandoc and Playwright.

## Layout
| folder | contents |
|---|---|
| `stonevessel/` | the core package: axis fitting, slicing, profiles, radius grids |
| `pipeline/` | download the data, shrink the meshes, build the radius grids |
| `analysis/<topic>/` | one script per test (`*.py`), its saved output (`*.txt`/`*.json`), and notes (`*.md`) |
| `papers/` | preprint sources |

## Reproduce
```bash
pip install -r requirements.txt
export SVM_WORK=$PWD/work          # where data and intermediate files go
pipeline/get_data.sh               # about 30 GB from Zenodo
pipeline/build_grids.sh            # several hours on one CPU
PYTHONPATH=. python3 analysis/modref/compare.py
```
Each analysis script prints the table that sits next to it as a `.txt` file.
Some scripts need extra captures, such as the 30° tilted scans or the native
Keyence `.vld2` projects. Those come from the same Zenodo deposits; the
docstring at the top of each script says what it needs.

## Data and credits
All scans are by **ScanCivilization** and are published on Zenodo under CC BY 4.0:

- Petrie Museum batch 0525: [10.5281/zenodo.24487860](https://doi.org/10.5281/zenodo.24487860)
- Petrie Museum batch 1225: [10.5281/zenodo.24487867](https://doi.org/10.5281/zenodo.24487867)
- Maximus Energy vessels: [10.5281/zenodo.24487877](https://doi.org/10.5281/zenodo.24487877)
- Modern Reference set: [10.5281/zenodo.24487885](https://doi.org/10.5281/zenodo.24487885)
- Manchester Museum: [10.5281/zenodo.24487873](https://doi.org/10.5281/zenodo.24487873)

The objects belong to the Petrie Museum (UCL), the Manchester Museum and private owners.
The vessels shown by UnchartedX were downloaded from the UnchartedX website some years ago.
They were offered open for research use at the time and are not redistributed here.

Native `.vld2` files are read with [vld2-reader](https://github.com/verax-antiquity/vld2-reader).

## Licence
The code is under the MIT licence. Text and results are CC BY 4.0.
