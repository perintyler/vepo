#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
manifest="$PWD/research/possibility/acquisition021.json"
d=$(mktemp -d "${TMPDIR%/}/robust71.XXXXXXXX")
if [[ $# == 0 ]];then
    mkdir "$d/a"
    python3.13 -B "$E/../obligations11/acquire.py" "$d/a" > "$d/a/sources.json"
    cmp "$d/a/sources.json" "$E/../obligations11/sources.json"
    set -- "$d/a"
fi
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
python3.13 -B build.py "$1" "$manifest" "$d/offers.json" | diff - rows.txt
cmp offers.json "$d/offers.json"
python3.13 -B suffix.py | diff - suffix.txt
python3.13 -B joint.py 85 | diff - attempt.txt
for q in 84 83 82; do python3.13 -B joint.py "$q" | diff - "$q.txt"; done
python3.13 -B verify.py | diff - check.txt
python3.13 -B proof.py | diff - proof.txt
