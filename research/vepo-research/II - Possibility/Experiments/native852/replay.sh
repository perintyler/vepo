#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f; do cmp "$E/${f##*/}" "$f"; done < "$E/changed.txt"
export CARGO_BUILD_JOBS=1
source "$E/env"
python3.13 -B -m unittest discover -s research/possibility -p test_source_bridge.py
python3.13 -B research/possibility/source_bridge.py |diff - "$E/native.log"
python3.13 -B - "$E" < "$E/panel852.py" |diff - "$E/sweep.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
