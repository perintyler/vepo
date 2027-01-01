#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/fiber84.XXXXXXXX")
if [[ $# == 0 ]];then
    mkdir "$d/a"
    python3.13 -B "$E/../obligations11/acquire.py" "$d/a" > "$d/a/sources.json"
    cmp "$d/a/sources.json" "$E/../obligations11/sources.json"
    set -- "$d/a"
fi
mkdir "$d/set"
python3.13 -B "$E/../contexts76/stage.py" "$1" "$PWD/research/possibility/dispatch021.json" "$d/set"
cmp "$E/../contexts76/keys.json" "$d/set/keys.json"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
python3.13 -B check.py |diff - structure.txt
python3.13 -B gates.py "$d/set" |diff - gates.txt
for f in unary cells proof direct;do python3.13 -B "$f.py"|diff - "$f.txt";done
python3.13 -B confirm.py "$d/set" |diff - final.txt
