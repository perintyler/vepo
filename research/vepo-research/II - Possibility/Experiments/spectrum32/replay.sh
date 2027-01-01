#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
export PYTHONPATH="$PWD/research/possibility"
d=$(mktemp -d "${TMPDIR%/}/spectrum32.XXXXXXXX")
echo "$d" >&2
if [[ $# == 0 ]]; then
    mkdir "$d/a"
    python3.13 -B "$E/../search14/acquire.py" "$d/a" > "$d/a/sources.json"
    cmp "$d/a/sources.json" "$E/../search14/sources.json"
    set -- "$d/a"
fi
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
python3.13 -B contexts.py "$1" | diff - shape
python3.13 -B controls.py | diff - controls.txt
python3.13 -B solve.py "$1" "$d/rows.json" | diff - result
cmp rows.json "$d/rows.json"
python3.13 -B hashed.py "$1" | diff - hash.txt
python3.13 -B verify.py "$1" | diff - verified.txt
