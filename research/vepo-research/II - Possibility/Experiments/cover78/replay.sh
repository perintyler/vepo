#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/cover78.XXXXXXXX")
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
python3.13 -B "$E/events.py" "$d/set" events.json |diff - "$E/events.txt"
python3.13 -B "$E/match.py" |diff - "$E/match.txt"
python3.13 -B "$E/verify.py" "$d/set" addresses.json |diff - "$E/verify.txt"
python3.13 -B "$E/baselines.py" |diff - "$E/baselines.txt"
python3.13 -B "$E/addresses.py" "$1" "$manifest" |diff - "$E/check.txt"
for s in events suite addresses;do cmp "$s.json" "$E/$s.json";done
