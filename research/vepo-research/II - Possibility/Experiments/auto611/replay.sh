#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r filename;do cmp "$E/${filename##*/}" "$filename";done < "$E/changed.txt"
for donor in old new;do
  python3.13 -B research/possibility/discover_callers.py --donor "$donor" --per-byte 1 --verify-formatter |diff - "$E/$donor-native.log"
done
python3.13 -B -m unittest discover -s research/possibility -p test_discover_callers.py
source "$E/env"
python3.13 -B "$E/control611.py" |diff - "$E/control.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
