#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
export PYTHONPATH="$PWD/research/possibility"
d=$(mktemp -d "${TMPDIR%/}/ambiguity38.XXXXXXXX")
echo "$d" >&2
if [[ $# == 0 ]]; then
    mkdir "$d/a" "$d/b"
    python3.13 -B "$E/../obligations11/acquire.py" "$d/a" > "$d/a/sources.json"
    cmp "$d/a/sources.json" "$E/../obligations11/sources.json"
    python3.13 -B "$E/../search14/acquire.py" "$d/b" > "$d/b/sources.json"
    cmp "$d/b/sources.json" "$E/../search14/sources.json"
    set -- "$d/a" "$d/b"
fi
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
python3.13 -B moments.py | diff - result
python3.13 -B limits.py | diff - limits.txt
python3.13 -B paths.py "$1" "$2" | diff - real.txt
python3.13 -B suffix.py | diff - suffix.txt
