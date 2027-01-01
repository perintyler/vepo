#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/contexts76.XXXXXXXX")
if [[ $# == 0 ]];then
    mkdir "$d/a"
    python3.13 -B "$E/../obligations11/acquire.py" "$d/a" > "$d/a/sources.json"
    cmp "$d/a/sources.json" "$E/../obligations11/sources.json"
    set -- "$d/a"
fi
python3.13 -B "$E/stage.py" "$1" "$PWD/research/possibility/dispatch021.json" "$d" |diff - "$E/stage.txt"
cmp "$E/keys.json" "$d/keys.json"
python3.13 -B "$E/native.py" "$d" "$d"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
cmp symbols.json "$d/symbols.json"
python3.13 -B contexts.py "$d" |diff - contexts.txt
python3.13 -B audit.py "$d" |diff - check.txt
