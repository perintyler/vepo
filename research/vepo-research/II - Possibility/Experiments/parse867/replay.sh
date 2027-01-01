#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test867.py" | diff - "$E/test.log"
d="${1:-$(cat "$E/../earlier836/cache")}"
if ! test -d "$d";then
    d=$(mktemp -d "${TMPDIR%/}/ground867.XXXXXXXX")
    python3.13 -B "$E/../earlier836/capture836.py" "$d" |diff - "$E/../earlier836/sources.json"
fi
CARGO_BUILD_JOBS=1 python3.13 -B "$E/audit867.py" "$d" |diff - "$E/main.log"
python3.13 -B "$E/brief867.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
