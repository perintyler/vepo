#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
id=898b30bde1129ac05ee2c715f50d5d7e2a99cebdb1adfa90965b6039d8118894
while read -r file; do
    vepo read "$id" "$file" | cmp - "$file"
    cmp "$file" "$E/${file##*/}"
    test ! -x "$file"
done < "$E/changed.txt"
python3.13 -B -m unittest discover -s research/possibility -v
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
if [[ $# == 0 ]]; then
    d=$(mktemp -d "${TMPDIR%/}/regret22.XXXXXXXX")
    echo "$d" >&2
    python3.13 -B ../search14/acquire.py "$d" > "$d/index.json"
    cmp ../search14/sources.json "$d/index.json"
else
    d="$1"
fi
python3.13 -B hard.py | diff - hard.txt
for t in real verify rival compare; do
    python3.13 -B "$t.py" "$d" | diff - "$t.txt"
done
