#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
if [[ $# == 0 ]]; then
    d=$(mktemp -d "${TMPDIR%/}/certcost57.XXXXXXXX")
    echo "$d" >&2
    python3.13 -B "$E/../obligations11/acquire.py" "$d" > "$d/sources.json"
    cmp "$d/sources.json" "$E/../obligations11/sources.json"
    set -- "$d"
fi
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
export PYTHONPATH="$E/../volume55"
python3.13 -B tiny.py | diff - tiny.txt
python3.13 -B real.py "$1" | diff - real.txt
python3.13 -B large.py "$1" | diff - large.txt
