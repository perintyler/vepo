#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/match99.XXXXXXXX")
python3.13 -B "$E/match.py" "$d" |diff - "$E/output"
for s in search audit;do python3.13 -B "$E/$s.py" "$d" |diff - "$E/$s.log";done
cmp "$E/match.json" "$d/match.json"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
