#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r filename;do cmp "$E/${filename##*/}" "$filename";done < "$E/changed.txt"
python3.13 -B research/possibility/source_frontier.py |diff - "$E/native.log"
python3.13 -B research/possibility/source_frontier.py --model "$E/native.log" |diff - "$E/model.log"
python3.13 -B -m unittest discover -s research/possibility -p test_repair_frontier.py
source "$E/env"
python3.13 -B - --saved < "$E/parity653.py"|diff - "$E/parity.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
