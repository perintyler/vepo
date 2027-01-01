#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f;do cmp "$E/${f##*/}" "$f";done < "$E/changed.txt"
cmp "$E/lift_example.json" research/possibility/lift_example.json
python3.13 -B -m unittest discover -s research/possibility -p test_source_policy.py
python3.13 -B research/possibility/source_policy.py --compare |diff - "$E/native.log"
python3.13 -B research/possibility/source_lift.py --max-paths 11 --max-flips 16 |diff - "$E/regression.log"
cmp "$E/../budget670/native.log" "$E/regression.log"
source "$E/env"
python3.13 -B "$E/proof680.py" |diff - "$E/lift_policy.json"
python3.13 -B "$E/cube680.py" |diff - "$E/cube.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
