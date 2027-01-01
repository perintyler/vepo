#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/donors93.XXXXXXXX")
python3.13 -B "$E/probe.py" "$d" |diff - "$E/output"
cmp "$E/witness.json" "$d/witness.json"
python3.13 -B "$E/high.py" "$d" |diff - "$E/high.log"
python3.13 -B "$E/toggle.py" "$d" |diff - "$E/toggle.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
