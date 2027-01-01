#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/pins.py" |diff - "$E/pins.txt"
if [[ $# == 0 ]];then
    d=$(mktemp -d "${TMPDIR%/}/transfer139.XXXXXXXX")
    python3.13 -B "$E/acquire.py" "$d" |diff - "$E/sources.json"
else
    d="$1"
fi
python3.13 -B "$E/trial.py" "$d"|diff - "$E/results.json"
python3.13 -B "$E/overlap.py"|diff - "$E/overlap.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
