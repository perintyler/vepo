#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f; do cmp "$E/${f##*/}" "$f"; done < "$E/changed.txt"
export CARGO_BUILD_JOBS=1
source "$E/env"
python3.13 -B "$E/greedy832.py" | diff - "$E/tradeoff_example.json"
python3.13 -B -m unittest discover -s research/possibility -p test_edit_frontier.py
python3.13 -B research/possibility/source_tradeoffs.py --distance 426 --max-edits 425 | diff - "$E/native.log"
python3.13 -B research/possibility/source_tradeoffs.py --model research/possibility/tradeoff_example.json --distance 409 --max-edits 411 | diff - "$E/custom.log"
python3.13 -B - "$E" < "$E/sweep832.py" | diff - "$E/sweep.log"
python3.13 -B - "$E" < "$E/compare832.py" | diff - "$E/compare.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
