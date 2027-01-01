#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/reach79.XXXXXXXX")
if [[ $# == 0 ]];then
    mkdir "$d/a"
    python3.13 -B "$E/../obligations11/acquire.py" "$d/a" > "$d/a/sources.json"
    cmp "$d/a/sources.json" "$E/../obligations11/sources.json"
    set -- "$d/a"
fi
mkdir "$d/set"
python3.13 -B "$E/../contexts76/stage.py" "$1" "$PWD/research/possibility/dispatch021.json" "$d/set"
cmp "$E/../contexts76/keys.json" "$d/set/keys.json"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
python3.13 -B dynamic.py "$d/set" "$d/answers.json" |diff - run.txt
cmp answers.json "$d/answers.json"
python3.13 -B valid.py "$d/set" |diff - valid.txt
