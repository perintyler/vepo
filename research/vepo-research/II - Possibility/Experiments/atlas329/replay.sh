#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f;do cmp "$f" "$E/${f##*/}";done < "$E/changed.txt"
python3.13 -B research/possibility/source_ordinal.py --check --ordinal 1000000000000 | diff - "$E/native.log"
python3.13 -B -m unittest discover -s research/possibility -v
cd "$E";shasum -a 256 -c EVIDENCE.sha256
