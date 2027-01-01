#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
id=c63bd0f96402f44f097d2408049f20586cf653be44e3478851230d9e20bedca6
while read -r f; do
    vepo read "$id" "$f" | cmp - "$f"
    cmp "$f" "$E/${f##*/}"
    test ! -x "$f"
done < "$E/changed.txt"
python3.13 -B -m unittest discover -s research/possibility -v
export PYTHONPATH="$PWD/research/possibility"
d=$(mktemp -d "${TMPDIR%/}/inverse40.XXXXXXXX")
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
python3.13 -P -B check.py "$1" "$2" | diff - confirmed.txt
