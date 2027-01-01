#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
export PYTHONPATH="$PWD/research/possibility"
if [[ $# == 0 ]]; then
    d=$(mktemp -d "${TMPDIR%/}/distinct37.XXXXXXXX")
    echo "$d" >&2
    python3.13 -B "$E/../obligations11/acquire.py" "$d" > "$d/sources.json"
    cmp "$d/sources.json" "$E/../obligations11/sources.json"
    set -- "$d"
fi
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
python3.13 -B distinct.py | diff - cases
python3.13 -B tiny.py | diff - tiny.txt
python3.13 -B real.py "$1" | diff - files.txt
python3.13 -B split.py "$1" | diff - split.txt
