#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/syndrome97.XXXXXXXX")
python3.13 -B "$E/upper.py" "$d" |diff - "$E/run.log"
python3.13 -B "$E/check.py" "$d" |diff - "$E/check.log"
cmp "$E/proof.json" "$d/proof.json"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
