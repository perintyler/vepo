#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
manifest="$PWD/research/possibility/acquisition021.json"
d=$(mktemp -d "${TMPDIR%/}/universe70.XXXXXXXX")
if [[ $# == 0 ]];then
    mkdir "$d/a"
    python3.13 -B "$E/../obligations11/acquire.py" "$d/a" > "$d/a/sources.json"
    cmp "$d/a/sources.json" "$E/../obligations11/sources.json"
    set -- "$d/a"
fi
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
python3.13 -B tiny.py | diff - tiny.txt
python3.13 -B run.py "$1" "$manifest" "$d" | diff - blind.txt
cmp "$d/keys.json" keys.json
cmp "$d/selected.json" selected.json
python3.13 -B labels.py "$1" | diff - labels.txt
