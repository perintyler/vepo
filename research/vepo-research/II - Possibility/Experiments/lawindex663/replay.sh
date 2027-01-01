#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r filename;do cmp "$E/${filename##*/}" "$filename";done < "$E/changed.txt"
python3.13 -B research/possibility/source_subsets.py |diff - "$E/native.log"
python3.13 -B research/possibility/source_subsets.py --all --rank 41850 |diff - "$E/other.log"
python3.13 -B -m unittest discover -s research/possibility -p test_law_index.py
source "$E/env"
python3.13 -B - --saved < "$E/parity663.py" |diff - "$E/parity.log"
python3.13 -B "$E/join663.py" |diff - "$E/join.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
