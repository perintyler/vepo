#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
(cd "$E";shasum -a 256 -c EVIDENCE.sha256)
d=$(mktemp -d "${TMPDIR%/}/feedback73.XXXXXXXX")
cmp "$E/offers.json" "$E/../robust71/offers.json"
cp "$E"/*.py "$E/offers.json" "$d"
cd "$d"
for s in run bit pair verify tiny;do
    python3.13 -B "$s.py" > "$s.txt"
    diff "$s.txt" "$E/$s.txt"
done
for s in plan three;do cmp "$s.json" "$E/$s.json";done
