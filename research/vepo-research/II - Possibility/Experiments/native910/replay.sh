#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f; do cmp "$E/${f##*/}" "$f"; done < "$E/changed.txt"
export CARGO_BUILD_JOBS=1
source "$E/env"
python3.13 -B -m unittest discover -s research/possibility -p test_source_optimum.py
python3.13 -B research/possibility/source_route.py |diff - "$E/default.log"
python3.13 -B research/possibility/source_route.py --strategy symbolic --revisions c8ae723a4f6807a3de66c787a23b5ff2f58a0dcc 1d20dd388ff75ce230120d22b345b1478a4abd2c |diff - "$E/legacy.log"
python3.13 -B research/possibility/source_route.py --strategy saturate --revisions 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 |cmp - "$E/saturate.log"
python3.13 -B research/possibility/source_optimum.py --objective size --emit --revisions 6b09f9c6cf1f22646c9e67ac417dcd67f1feb82b 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 |cmp - "$E/native.log"
python3.13 -B research/possibility/source_optimum.py --objective changed --revisions 20e95f5c848fc0a6a76b78eba51c3ac53ff69f94 d6036f206787580a4b0f6d8548b43e1579589ecf |cmp - "$E/latest.log"
python3.13 -B - "$E" < "$E/panel910.py" |cmp - "$E/sweep.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
