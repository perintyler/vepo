#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
if [[ $# == 0 ]]; then
    d=$(mktemp -d "${TMPDIR%/}/direct54.XXXXXXXX")
    echo "$d" >&2
    python3.13 -B "$E/../obligations11/acquire.py" "$d" > "$d/sources.json"
    cmp "$d/sources.json" "$E/../obligations11/sources.json"
    set -- "$d"
fi
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
python3.13 -B small.py | diff - small.txt
python3.13 -B oracle.py "$1" | diff - real.txt
