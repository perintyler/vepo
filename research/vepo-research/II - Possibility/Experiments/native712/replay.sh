#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f; do cmp "$E/${f##*/}" "$f"; done < "$E/changed.txt"
source "$E/env"
python3.13 -B "$E/gen712.py"|diff - "$E/effect_example.json"
python3.13 -B -m unittest discover -s research/possibility -p test_source_effects.py
python3.13 -B research/possibility/source_effects.py --unit --price 0 --rank 105553116266495 --compare |diff - "$E/native.log"
python3.13 -B research/possibility/source_effects.py --price 2 --rank 1 --compare |diff - "$E/bytes.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
