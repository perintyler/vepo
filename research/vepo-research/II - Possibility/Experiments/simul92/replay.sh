#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
python3.13 -B "$E/verify.py" "$E" |diff - "$E/verify.log"
d=$(mktemp -d "${TMPDIR%/}/simul92.XXXXXXXX")
python3.13 -B "$E/bounded.py" "$d" | diff - "$E/output"
cmp "$E/pred.json" "$d/pred.json"
