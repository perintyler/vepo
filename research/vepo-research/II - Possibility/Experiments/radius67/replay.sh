#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
id=c1dff2d2e8fff2906207ff5931267aff267d4ae758e6f51f4ef22c329e71f055
for f in line_edits.py alignment.py synthesis.py; do
    vepo read "$id" research/possibility/"$f" | cmp - research/possibility/"$f"
done
source "$E/env"
d=$(mktemp -d "${TMPDIR%/}/radius67.XXXXXXXX")
echo "$d" >&2
if [[ $# == 0 ]]; then
    mkdir "$d/a" "$d/b"
    python3.13 -B "$E/../obligations11/acquire.py" "$d/a" > "$d/a/sources.json"
    cmp "$d/a/sources.json" "$E/../obligations11/sources.json"
    python3.13 -B "$E/../search14/acquire.py" "$d/b" > "$d/b/sources.json"
    cmp "$d/b/sources.json" "$E/../search14/sources.json"
    set -- "$d/a" "$d/b"
fi
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
python3.13 -B tiny.py | diff - tiny.txt
python3.13 -B realrun.py "$1" "$2" | diff - trial.txt
