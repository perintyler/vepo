#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f; do cmp "$f" "$E/${f##*/}";done < "$E/changed.txt"
python3.13 -B research/possibility/spelling_bit.py |diff - "$E/native.log"
cmp "$E/stage.log" "$E/native.log"
python3.13 -B -m unittest discover -s research/possibility -v
CHECK_CHANGED_FILES="$(cat "$E/changed.txt")" CARGO_BUILD_JOBS=1 RUST_TEST_THREADS=1 vepo check 4c5585d5abfca8a82793257b39355de08b37f0dbd0067a471e5beda5944a859e
cd "$E";shasum -a 256 -c EVIDENCE.sha256
