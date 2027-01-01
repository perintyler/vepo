#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/pack103.XXXXXXXX")
python3.13 -B "$E/bounds.py" "$d" |diff - "$E/run.log"
for f in "$d"/*.json;do cmp "$f" "$E/${f##*/}";done
cd "$E";shasum -a 256 -c EVIDENCE.sha256
