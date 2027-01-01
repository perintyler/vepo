#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r filename;do cmp "$E/${filename##*/}" "$filename";done < "$E/changed.txt"
python3.13 -B research/possibility/translate_callers.py --mapping 1ac71b6244a4ffb1466c907fc46676c69d5d1f33d39418f4e4f107381f95f2d9 --verify-formatter |diff - "$E/native.log"
python3.13 -B -m unittest discover -s research/possibility -p test_translate_callers.py
source "$E/env"
python3.13 -B "$E/smoke634.py" |diff - "$E/smoke.log"
python3.13 -B "$E/control634.py" |diff - "$E/control.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
