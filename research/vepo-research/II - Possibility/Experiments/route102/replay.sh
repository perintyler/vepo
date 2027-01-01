#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/route102.XXXXXXXX")
cp "$E/adapt.py" "$d"
python3.13 -B "$d/adapt.py"
cmp "$d/compiled.py" "$E/compiled.py"
python3.13 -B "$E/router.py" |diff - "$E/output"
python3.13 -B "$E/rare.py" |diff - "$E/rare.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
