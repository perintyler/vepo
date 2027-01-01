#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
id=7566b4219f4c7cba33d2f057d39e0fb6cc0dc4bf0d5324f360d5df98e4e6a7e3
while read -r f; do
    vepo read "$id" "$f" | cmp - "$f"
    cmp "$f" "$E/${f##*/}"
    test ! -x "$f"
done < "$E/changed.txt"
export PYTHONPATH="$PWD/research/possibility"
python3.13 -B -m unittest discover -s research/possibility -v
d=$(mktemp -d "${TMPDIR%/}/menus26.XXXXXXXX")
echo "$d" >&2
if [[ $# == 0 ]]; then
    mkdir "$d/a" "$d/b"
    python3.13 -B "$E/../search14/acquire.py" "$d/a" > "$d/a/sources.json"
    cmp "$d/a/sources.json" "$E/../search14/sources.json"
    python3.13 -B "$E/../obligations11/acquire.py" "$d/b" > "$d/b/sources.json"
    cmp "$d/b/sources.json" "$E/../obligations11/sources.json"
    set -- "$d/a" "$d/b"
fi
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
python3.13 -B examples.py
python3.13 -B measure.py "$1" "$d/results.json" | diff - measure.txt
cmp results.json "$d/results.json"
python3.13 -B frozen.py "$1" "$d/conservative.json" | diff - frozen.txt
cmp conservative.json "$d/conservative.json"
python3.13 -B distinct.py "$1" "$2" | diff - distinct.txt
python3.13 -B witness.py "$1" "$2" "$d/certificate.json" | diff - witness.txt
cmp certificate.json "$d/certificate.json"
