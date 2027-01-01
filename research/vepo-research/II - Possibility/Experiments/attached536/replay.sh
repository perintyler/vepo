#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
for f in $(cat "$E/changed.txt");do cmp "$E/${f##*/}" "$f";done
python3.13 -B research/possibility/attached_ordinal.py --check --ordinal 1000000000000 | diff - "$E/native.log"
python3.13 -B -m unittest discover -s research/possibility -p test_attached_ordinal.py
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
