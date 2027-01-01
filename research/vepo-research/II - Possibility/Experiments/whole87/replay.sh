#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/whole87.XXXXXXXX")
if [[ $# == 0 ]];then
    for f in obligations11 search14;do
        python3.13 -B "$E/../$f/acquire.py" "$d/$f" > "$d/$f.json"
        cmp "$d/$f.json" "$E/../$f/sources.json"
    done
    set -- "$d/obligations11" "$d/search14"
fi
python3.13 -B "$E/whole.py" "$1" "$2" "$d" | diff - "$E/output"
python3.13 -B "$E/check.py" "$d" | diff - "$E/check.log"
for f in "$d"/[0-9]*.json;do cmp "$f" "$E/${f##*/}";done
cd "$E";shasum -a 256 -c EVIDENCE.sha256
