#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/slice98.XXXXXXXX")
python3.13 -B "$E/slice.py" "$d" |diff - "$E/output"
cmp "$d/slices.json" "$E/slices.json"
for f in equal count;do python3.13 -B "$E/$f.py" "$d" |diff - "$E/$f.log";done
cd "$E";shasum -a 256 -c EVIDENCE.sha256
