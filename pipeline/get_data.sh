#!/usr/bin/env bash
# Download the ScanCivilization Zenodo deposits (CC BY 4.0) and unpack the "Publish" STLs.
# Usage: SVM_WORK=/path/to/work pipeline/get_data.sh [record ...]
set -euo pipefail
WORK=${SVM_WORK:-$(dirname "$0")/../work}
RECS=${*:-"24487860 24487867 24487877 24487885 24487873"}
mkdir -p "$WORK/zip" "$WORK/stl"
for r in $RECS; do
  curl -sSf "https://zenodo.org/api/records/$r" | python3 -c '
import json,sys
for f in json.load(sys.stdin)["files"]:
    if f["key"].endswith(".zip"): print(f["links"]["self"], f["key"], f["checksum"].split(":")[1])' |
  while read -r url key md5; do
    z="$WORK/zip/$key"
    [ -f "$z" ] && echo "$md5  $z" | md5sum -c --quiet 2>/dev/null && continue
    curl -sSfL --retry 4 -o "$z" "$url"
    echo "$md5  $z" | md5sum -c --quiet
    unzip -o -q -j "$z" '*Publish*/*.stl' -d "$WORK/stl" || true
    echo "$key ok"
  done
done
