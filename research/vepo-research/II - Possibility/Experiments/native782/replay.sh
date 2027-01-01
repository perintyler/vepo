#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f; do cmp "$E/${f##*/}" "$f"; done < "$E/changed.txt"
source "$E/env"
python3.13 -B -m unittest discover -s research/possibility -p test_effect_consensus.py
python3.13 -B research/possibility/source_consensus.py | diff - "$E/native.log"
python3.13 -B research/possibility/source_consensus.py --delay 2 | diff - "$E/other.log"
python3.13 -B "$E/compare782.py" | diff - "$E/compare.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
