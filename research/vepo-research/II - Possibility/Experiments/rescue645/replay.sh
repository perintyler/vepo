#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r filename;do cmp "$E/${filename##*/}" "$filename";done < "$E/changed.txt"
python3.13 -B research/possibility/repair_sources.py |diff - "$E/native.log"
python3.13 -B research/possibility/repair_sources.py --model "$E/native.log" |diff - "$E/model.log"
python3.13 -B -m unittest discover -s research/possibility -p test_repair_sources.py
source "$E/env"
python3.13 -B "$E/parity645.py"|diff - "$E/parity.log"
python3.13 -B "$E/control645.py" --saved |diff - "$E/control.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
