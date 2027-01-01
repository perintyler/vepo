#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f;do cmp "$f" "$E/${f##*/}";done < "$E/changed.txt"
python3.13 -B research/possibility/direct_route.py |diff - "$E/native.log"
cmp "$E/native.log" "$E/stage.log"
python3.13 -B -m unittest discover -s research/possibility -v
cd "$E";shasum -a 256 -c EVIDENCE.sha256
