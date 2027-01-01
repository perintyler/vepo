#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/cohorts82.XXXXXXXX")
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
python3.13 -B "$E/quotient.py" "$d/set" . |diff - "$E/results.txt"
python3.13 -B "$E/inspect_rows.py" "$d/set" |diff - "$E/inspect.txt"
python3.13 -B "$E/relation.py" "$d/set" . |diff - "$E/bounds.txt"
python3.13 -B "$E/tests.py" "$d/set" |diff - "$E/verify.txt"
python3.13 -B "$E/mass.py" |diff - "$E/mass.txt"
for f in *.json;do cmp "$f" "$E/$f";done
