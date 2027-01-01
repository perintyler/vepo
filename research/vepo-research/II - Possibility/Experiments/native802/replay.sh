#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f; do cmp "$E/${f##*/}" "$f"; done < "$E/changed.txt"
source "$E/env"
python3.13 -B -m unittest discover -s research/possibility -p test_factored_query.py
python3.13 -B research/possibility/source_score.py | diff - "$E/native.log"
python3.13 -B research/possibility/source_score.py --weights "$E/weights.json" | diff - "$E/custom.log"
python3.13 -B - "$E" < "$E/sweep802.py" | diff - "$E/sweep.log"
python3.13 -B - "$E" < "$E/compare802.py" | diff - "$E/compare.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
