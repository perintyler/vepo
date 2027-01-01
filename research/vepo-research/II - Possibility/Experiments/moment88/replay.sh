#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/moment88.XXXXXXXX")
if [[ $# == 0 ]];then
    for f in obligations11 search14;do
        python3.13 -B "$E/../$f/acquire.py" "$d/$f" > "$d/$f.json"
        cmp "$d/$f.json" "$E/../$f/sources.json"
    done
    set -- "$d/obligations11" "$d/search14"
fi
python3.13 -B "$E/stage.py" "$1" "$2" "$d" | diff - "$E/stage2.log"
for f in "$d"/[0-9]*.json;do cmp "$f" "$E/${f##*/}";done
python3.13 -B "$E/moment.py" "$d" |diff - "$E/output"
python3.13 -B "$E/test.py" |diff - "$E/test.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
