#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
id=47650ffd9df5d5892f7174117123b3fcc514c5cfbd9752b462e9d043ec575ddb
while read -r f; do
    vepo read "$id" "$f" | cmp - "$f"
    cmp "$f" "$E/${f##*/}"
    test ! -x "$f"
done < "$E/changed.txt"
python3.13 -B -m unittest discover -s research/possibility -v
source "$E/env"
manifest="$PWD/research/possibility/dispatch021.json"
before="$PWD/research/possibility/acquisition021.json"
d=$(mktemp -d "${TMPDIR%/}/dispatch75.XXXXXXXX")
if [[ $# == 0 ]];then
    mkdir "$d/a"
    python3.13 -B "$E/../obligations11/acquire.py" "$d/a" > "$d/a/sources.json"
    cmp "$d/a/sources.json" "$E/../obligations11/sources.json"
    set -- "$d/a"
fi
python3.13 -B research/possibility/dispatch.py "$manifest" --answers "$E/answers.json" | diff - "$E/cli.json"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
python3.13 -B stage.py "$1" "$before" "$d" | diff - stage.txt
for s in keys charges dispatch021;do cmp "$d/$s.json" "$s.json";done
python3.13 -B coverage.py | diff - coverage.txt
python3.13 -P -B exercise.py "$1" "$manifest" "$d/answers.json" | diff - saved.txt
cmp "$d/answers.json" answers.json
