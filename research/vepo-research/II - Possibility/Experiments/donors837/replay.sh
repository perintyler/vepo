#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d="${1:-$(cat "$E/../earlier836/cache")}"
if ! test -d "$d";then
    d=$(mktemp -d "${TMPDIR%/}/earlier836.XXXXXXXX")
    python3.13 -B "$E/../earlier836/capture836.py" "$d" |diff - "$E/../earlier836/sources.json"
fi
python3.13 -B "$E/extract837.py" "$d" |diff - "$E/data.log"
python3.13 -B "$E/donors837.py" |diff - "$E/main.log"
python3.13 -B "$E/brief837.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
