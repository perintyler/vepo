#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f; do cmp "$E/${f##*/}" "$f"; done < "$E/changed.txt"
source "$E/env"
python3.13 -B -m unittest discover -s research/possibility -p test_source_nearest.py
python3.13 -B research/possibility/source_nearest.py --last --compare | diff - "$E/native.log"
python3.13 -B research/possibility/source_nearest.py --last --compare --prefer-true | diff - "$E/alternate.log"
python3.13 -B "$E/bench738.py" | diff - "$E/bench.log"
python3.13 -B "$E/paired738.py" | diff - "$E/paired.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
