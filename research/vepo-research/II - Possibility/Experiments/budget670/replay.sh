#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r filename;do cmp "$E/${filename##*/}" "$filename";done < "$E/changed.txt"
python3.13 -B research/possibility/source_lift.py --max-paths 11 --max-flips 16 |diff - "$E/native.log"
python3.13 -B research/possibility/source_lift.py --max-paths 12 --max-flips 16 |diff - "$E/other.log"
python3.13 -B -m unittest discover -s research/possibility -p test_source_lift.py
source "$E/env"
python3.13 -B - --saved < "$E/parity670.py" |diff - "$E/parity.log"
python3.13 -B "$E/join670.py" |diff - "$E/join.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
