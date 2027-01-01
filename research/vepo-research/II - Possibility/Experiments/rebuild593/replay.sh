#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r filename;do cmp "$E/${filename##*/}" "$filename";done < "$E/changed.txt"
python3.13 -B research/possibility/caller_rewards.py --keep 1431 --per-byte 1/3 --reward 1601=8000 --verify-formatter |diff - "$E/native.log"
python3.13 -B -m unittest discover -s research/possibility -p test_caller_rewards.py
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
