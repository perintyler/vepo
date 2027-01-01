#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
id=d783ddb9fe01fe19b6c22a0318177e7e4093b4ca3e3d9fed98e11d2985ab3eba
for f in line_edits.py closure.py; do
    vepo read "$id" research/possibility/"$f" | cmp - research/possibility/"$f"
done
export PYTHONPATH="$PWD/research/possibility:$E/../nearest41"
d=$(mktemp -d "${TMPDIR%/}/separator47.XXXXXXXX")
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
if python3.13 -B tiny.py 2>"$d/stop"; then exit 1; fi
grep 'assert checks<=2000000' "$d/stop"
python3.13 -B tailcheck.py | diff - tail.txt
python3.13 -B probe.py "$1" "$2" | diff - actual.txt
