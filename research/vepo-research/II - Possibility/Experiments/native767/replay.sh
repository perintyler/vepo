#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f; do cmp "$E/${f##*/}" "$f"; done < "$E/changed.txt"
source "$E/env"
python3.13 -B -m unittest discover -s research/possibility -p test_effect_spectrum.py
python3.13 -B research/possibility/source_spectrum.py --last | diff - "$E/native.log"
python3.13 -B - < "$E/bench767.py" | diff - "$E/bench.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
