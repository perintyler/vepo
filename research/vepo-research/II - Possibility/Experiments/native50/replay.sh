#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
id=d783ddb9fe01fe19b6c22a0318177e7e4093b4ca3e3d9fed98e11d2985ab3eba
for f in line_edits.py closure.py; do
    vepo read "$id" research/possibility/"$f" | cmp - research/possibility/"$f"
done
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/native50.XXXXXXXX")
echo "$d" >&2
if [[ $# == 0 ]]; then
    mkdir "$d/a" "$d/b"
    python3.13 -B "$E/../obligations11/acquire.py" "$d/a" > "$d/a/sources.json"
    cmp "$d/a/sources.json" "$E/../obligations11/sources.json"
    python3.13 -B "$E/../search14/acquire.py" "$d/b" > "$d/b/sources.json"
    cmp "$d/b/sources.json" "$E/../search14/sources.json"
    set -- "$d/a" "$d/b"
fi
(cd "$E"; shasum -a 256 -c EVIDENCE.sha256)
mkdir "$d/out"
python3.13 -B "$E/prepare.py" "$1" "$2" "$d/out" | diff - "$E/again.log"
cmp "$d/out/keys.json" "$E/keys.json"
cmp "$d/out/model.json" "$E/model.json"
python3.13 -B "$E/native.py" "$d/out" "$d/out"
cmp "$d/out/labels.json" "$E/labels.json"
cmp "$d/out/files.json" "$E/files.json"
python3.13 -B "$E/validate.py" "$1" "$2" "$d/out" | diff - "$E/result.txt"
