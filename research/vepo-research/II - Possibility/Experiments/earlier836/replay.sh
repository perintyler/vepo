#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/pins836.py" |diff - "$E/pins.txt"
d="${1:-$(cat "$E/cache")}"
if ! test -d "$d";then
    d=$(mktemp -d "${TMPDIR%/}/earlier836.XXXXXXXX")
    python3.13 -B "$E/capture836.py" "$d" |diff - "$E/sources.json"
fi
python3.13 -B "$E/earlier836.py" "$d" |diff - "$E/main.log"
python3.13 -B "$E/brief836.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
