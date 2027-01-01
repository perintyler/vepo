#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/suite80.XXXXXXXX")
if [[ $# == 0 ]];then
    mkdir "$d/a"
    python3.13 -B "$E/../obligations11/acquire.py" "$d/a" > "$d/a/sources.json"
    cmp "$d/a/sources.json" "$E/../obligations11/sources.json"
    set -- "$d/a"
fi
mkdir "$d/set"
manifest="$PWD/research/possibility/dispatch021.json"
python3.13 -B "$E/../contexts76/stage.py" "$1" "$manifest" "$d/set"
cmp "$E/../contexts76/keys.json" "$d/set/keys.json"
(cd "$E";shasum -a 256 -c EVIDENCE.sha256)
cd "$d"
python3.13 -B "$E/scope.py" "$d/set" . |diff - "$E/scope.txt"
python3.13 -B "$E/encode.py" |diff - "$E/code.txt"
python3.13 -B "$E/address.py" "$1" "$manifest" |diff - "$E/address.txt"
python3.13 -B "$E/tiny.py" |diff - "$E/tiny.txt"
for f in *.json;do cmp "$f" "$E/$f";done
