#!/usr/bin/env bash
# Shrink each STL to 400k triangles and build its radius grid in $SVM_WORK/oor/NAME.json.
set -euo pipefail
cd "$(dirname "$0")/.."
WORK=${SVM_WORK:-work}
mkdir -p "$WORK/small" "$WORK/oor"
for f in "$WORK"/stl/*.stl; do
  n=$(basename "$f" .stl)
  [ -f "$WORK/oor/$n.json" ] && continue
  python3 pipeline/shrink.py "$f" "$WORK/small/$n.stl"
  PYTHONPATH=. python3 pipeline/oor_run.py "$WORK/small/$n.stl" "$WORK/oor/$n.json" || echo "$n FAILED (axis fit)"
done
