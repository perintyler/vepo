#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
for f in $(cat "$E/changed.txt");do cmp "$E/${f##*/}" "$f";done
python3.13 -B research/possibility/spelling_layout.py | diff - "$E/native.log"
python3.13 -B -m unittest discover -s research/possibility -p test_spelling_layout.py
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
