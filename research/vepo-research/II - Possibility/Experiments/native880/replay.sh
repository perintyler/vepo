#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f; do cmp "$E/${f##*/}" "$f"; done < "$E/changed.txt"
export CARGO_BUILD_JOBS=1
source "$E/env"
python3.13 -B -m unittest discover -s research/possibility -p test_route_symbolic.py
python3.13 -B research/possibility/source_route.py |diff - "$E/default.log"
python3.13 -B research/possibility/source_route.py --strategy symbolic --revisions c8ae723a4f6807a3de66c787a23b5ff2f58a0dcc 1d20dd388ff75ce230120d22b345b1478a4abd2c |diff - "$E/direct.log"
python3.13 -B - "$E" < "$E/panel880.py" |diff - "$E/sweep.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
