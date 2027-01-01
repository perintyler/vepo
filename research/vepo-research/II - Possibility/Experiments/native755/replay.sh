#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f; do cmp "$E/${f##*/}" "$f"; done < "$E/changed.txt"
source "$E/env"
python3.13 -B -m unittest discover -s research/possibility -p test_distance_layers.py
python3.13 -B research/possibility/source_nearest.py --extra-flip --last --compare | diff - "$E/native.log"
python3.13 -B research/possibility/source_nearest.py --extra-flip --last --compare --prefer-true | diff - "$E/alternate.log"
python3.13 -B research/possibility/source_nearest.py --last --compare | diff - "$E/default.log"
python3.13 -B "$E/bench755.py" | diff - "$E/bench.log"
python3.13 -B "$E/compare755.py" | diff - "$E/compare.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
