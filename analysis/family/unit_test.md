# Is there a measuring unit in Naqada jar sizes? (18 Dec 2026)

Script: `unit_test.py`. Output: `unit_test.txt`.

The test used 68 measurements from 20 Petrie jars:
- max diameter, from the scan;
- rim and base diameter, from the scan;
- height, from the catalogue.

I scored every trial unit from 5 to 80 mm by how well the sizes fall on whole multiples of it. For comparison I made 2000 shuffled versions of the data, with each size multiplied by a random factor between 0.8 and 1.25. That keeps the spread of sizes but breaks any unit.

**Result: no unit.** The best unit, 80 mm, scores no better than the shuffled data does (p = 0.77). Dynastic digit (18.7 mm), two digits (37.5 mm) and palm (75 mm) all score lower still.

Caveats:
- **Small sample:** 20 jars is not many.
- **Damage and partial scans:** these change the scanned sizes.
- **Catalogue heights:** these are rounded to whole cm.
- **Rim and base diameters:** the plane fit gives only a rough value.

A unit of a few mm could not be detected with this data. A unit of 15–80 mm could have been detected, and is not there.
