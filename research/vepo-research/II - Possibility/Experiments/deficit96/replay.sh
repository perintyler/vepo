#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/deficit96.XXXXXXXX")
python3.13 -B "$E/scan.py" |diff - "$E/output"
python3.13 -B "$E/pack.py" "$d" |diff - "$E/pack.log"
cmp "$E/certificate.json" "$d/certificate.json"
python3.13 -B "$E/verify.py" "$d" |diff - "$E/verify.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
