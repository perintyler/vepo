#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/lift90.XXXXXXXX")
python3.13 -B "$E/lift.py" "$d" |diff - "$E/output"
python3.13 -B "$E/check.py" "$d" |diff - "$E/check.log"
for f in "$d"/[0-9]*.json;do cmp "$f" "$E/${f##*/}";done
cd "$E";shasum -a 256 -c EVIDENCE.sha256
