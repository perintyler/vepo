#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/back89.XXXXXXXX")
python3.13 -B "$E/back.py" "$d" |diff - "$E/output"
python3.13 -B "$E/compact.py" "$d" |diff - "$E/retry.log"
python3.13 -B "$E/order.py" "$d" |diff - "$E/order.log"
python3.13 -B "$E/forward.py" "$d" |diff - "$E/forward.log"
python3.13 -B "$E/test.py" "$d" |diff - "$E/test.log"
for f in "$d"/[0-9]*.json;do cmp "$f" "$E/${f##*/}";done
cd "$E";shasum -a 256 -c EVIDENCE.sha256
