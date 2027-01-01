#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/dictionary83.XXXXXXXX")
if [[ $# == 0 ]];then
    mkdir "$d/a"
    python3.13 -B "$E/../obligations11/acquire.py" "$d/a" > "$d/a/sources.json"
    cmp "$d/a/sources.json" "$E/../obligations11/sources.json"
    set -- "$d/a"
fi
mkdir "$d/set"
python3.13 -B "$E/../contexts76/stage.py" "$1" "$PWD/research/possibility/dispatch021.json" "$d/set"
cmp "$E/../contexts76/keys.json" "$d/set/keys.json"
(cd "$E";shasum -a 256 -c EVIDENCE.sha256)
cd "$d"
python3.13 -B "$E/limits.py" "$d/set" . |diff - "$E/bounds.txt"
python3.13 -B "$E/basic.py" |diff - "$E/curves.txt"
python3.13 -B "$E/curves.py" |diff - "$E/revised.txt"
python3.13 -B "$E/witnesses.py" |diff - "$E/witnesses.txt"
python3.13 -B "$E/check.py" |diff - "$E/check.txt"
for f in *.json;do cmp "$f" "$E/$f";done
