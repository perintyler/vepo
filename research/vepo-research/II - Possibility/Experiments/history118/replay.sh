#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/history118.XXXXXXXX")
python3.13 -B "$E/pins.py" |diff - "$E/pins.txt"
if [[ $# == 0 ]];then
    python3.13 -B "$E/acquire.py" "$d" |diff - "$E/sources.json"
else
    d="$1"
fi
python3.13 -B "$E/holdout.py" "$d"|diff - "$E/results.json"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
