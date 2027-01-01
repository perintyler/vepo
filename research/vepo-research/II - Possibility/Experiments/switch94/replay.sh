#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/switch94.XXXXXXXX")
python3.13 -B "$E/suffix.py" "$d" |diff - "$E/suffix.log"
python3.13 -B "$E/trim.py" "$d" |diff - "$E/trim.log"
python3.13 -B "$E/tiny.py" |diff - "$E/tiny.log"
for f in "$d"/*.json;do cmp "$f" "$E/${f##*/}";done
cd "$E";shasum -a 256 -c EVIDENCE.sha256
