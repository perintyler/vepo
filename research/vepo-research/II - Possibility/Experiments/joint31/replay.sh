#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
export PYTHONPATH="$PWD/research/possibility"
d=$(mktemp -d "${TMPDIR%/}/joint31.XXXXXXXX")
echo "$d" >&2
if [[ $# == 0 ]]; then
    mkdir "$d/a" "$d/b"
    python3.13 -B "$E/../search14/acquire.py" "$d/a" > "$d/a/sources.json"
    cmp "$d/a/sources.json" "$E/../search14/sources.json"
    python3.13 -B "$E/../obligations11/acquire.py" "$d/b" > "$d/b/sources.json"
    cmp "$d/b/sources.json" "$E/../obligations11/sources.json"
    set -- "$d/a" "$d/b"
fi
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
python3.13 -B topology.py "$1" | diff - shape
python3.13 -B tiny.py | diff - tiny.txt
python3.13 -B real.py "$1" "$d/rows.json" | diff - real.txt
cmp rows.json "$d/rows.json"
python3.13 -B witness.py "$1" "$2" | diff - witness.txt
