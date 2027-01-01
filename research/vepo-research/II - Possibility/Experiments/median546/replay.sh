#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r path;do cmp "$E/${path##*/}" "$path";done < "$E/changed.txt"
python3.13 -B research/possibility/byte_median.py --verify-formatter |diff - "$E/native.log"
python3.13 -B -m unittest discover -s research/possibility -p test_byte_median.py
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
