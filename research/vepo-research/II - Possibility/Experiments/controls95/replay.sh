#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/controls95.XXXXXXXX")
python3.13 -B "$E/ctrl.py" "$d" | diff - "$E/output"
for s in expand debug joint expose target tiny rank;do
    python3.13 -B "$E/$s.py" "$d" |diff - "$E/$s.log"
done
for f in "$d"/*.json;do cmp "$f" "$E/${f##*/}";done
cd "$E";shasum -a 256 -c EVIDENCE.sha256
