#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
id=d783ddb9fe01fe19b6c22a0318177e7e4093b4ca3e3d9fed98e11d2985ab3eba
while read -r f; do
    vepo read "$id" "$f" | cmp - "$f"
    cmp "$f" "$E/${f##*/}"
    test ! -x "$f"
done < "$E/changed.txt"
python3.13 -B -m unittest discover -s research/possibility -v
export PYTHONPATH="$PWD/research/possibility"
d=$(mktemp -d "${TMPDIR%/}/synthesis45.XXXXXXXX")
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
python3.13 -P -B real_saved.py "$1" "$2" | diff - real.txt
