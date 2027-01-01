#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
id=0b214981bc7f98acf622517dd5e319930f99316d9961f782a2eeeeecb360f25b
while read -r f; do
    vepo read "$id" "$f" | cmp - "$f"
    cmp "$f" "$E/${f##*/}"
    test ! -x "$f"
done < "$E/changed.txt"
python3.13 -B -m unittest discover -s research/possibility -v
if [[ $# == 1 ]]; then
    source "$E/env"
    python3.13 -P -B "$E/cached.py" "$1" | diff - "$E/live.json"
else
    python3.13 -B research/possibility/reuse_curve.py | diff - "$E/live.json"
fi
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
