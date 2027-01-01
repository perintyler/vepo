#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
export PYTHONPATH="$PWD/research/possibility"
d=$(mktemp -d "${TMPDIR%/}/cyclic35.XXXXXXXX")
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
python3.13 -B pilot.py "$1" | diff - result
python3.13 -B pilot2.py "$1" | diff - result2
python3.13 -B focused.py "$1" | diff - result3
python3.13 -B final.py "$1" "$d/final.json" | diff - outcome
cmp final.json "$d/final.json"
python3.13 -B maximum.py "$1" "$d/extra.json" | diff - width.txt
cmp extra.json "$d/extra.json"
python3.13 -B verify.py "$1" "$2" | diff - verified.txt
python3.13 -B tiny.py | diff - tiny.txt
