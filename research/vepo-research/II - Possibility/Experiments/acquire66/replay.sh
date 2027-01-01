#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
id=c1dff2d2e8fff2906207ff5931267aff267d4ae758e6f51f4ef22c329e71f055
while read -r f; do
    vepo read "$id" "$f" | cmp - "$f"
    cmp "$f" "$E/${f##*/}"
    test ! -x "$f"
done < "$E/changed.txt"
python3.13 -B -m unittest discover -s research/possibility -v
export PYTHONPATH="$PWD/research/possibility"
d=$(mktemp -d "${TMPDIR%/}/acquire66.XXXXXXXX")
echo "$d" >&2
if [[ $# == 0 ]]; then
    mkdir "$d/a"
    python3.13 -B "$E/../obligations11/acquire.py" "$d/a" > "$d/a/sources.json"
    cmp "$d/a/sources.json" "$E/../obligations11/sources.json"
    set -- "$d/a"
fi
manifest="$PWD/research/possibility/acquisition021.json"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
python3.13 -P -B real.py "$1" "$manifest" "$d/answers.json" | diff - saved.txt
cmp answers.json "$d/answers.json"
python3.13 -P -B cli.py "$1" "$manifest" | diff - cli.txt
