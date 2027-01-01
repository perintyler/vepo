#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/attain104.XXXXXXXX")
python3.13 -B "$E/search.py" "$d" |diff - "$E/output"
cmp "$E/witness.json" "$d/witness.json"
for s in branch test;do python3.13 -B "$E/$s.py" |diff - "$E/$s.log";done
cd "$E";shasum -a 256 -c EVIDENCE.sha256
