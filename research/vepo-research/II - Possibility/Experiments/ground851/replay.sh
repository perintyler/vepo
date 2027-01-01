#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/cert851.py" | diff - "$E/cert.log"
for t in low normal; do python3.13 -B "$E/open851.py" "$t" |diff - "$E/$t.log";done
d="${1:-$(cat "$E/../earlier836/cache")}"
if ! test -d "$d";then
    d=$(mktemp -d "${TMPDIR%/}/ground851.XXXXXXXX")
    python3.13 -B "$E/../earlier836/capture836.py" "$d" |diff - "$E/../earlier836/sources.json"
fi
python3.13 -B "$E/audit851.py" "$d" |diff - "$E/main.log"
python3.13 -B "$E/brief851.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
