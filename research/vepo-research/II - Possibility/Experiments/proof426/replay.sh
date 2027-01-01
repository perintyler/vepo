#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f; do cmp "$f" "$E/${f##*/}";done < "$E/changed.txt"
python3.13 -B research/possibility/spelling_schedule.py |diff - "$E/native.log"
cmp "$E/stage.log" "$E/native.log"
python3.13 -B -m unittest discover -s research/possibility -v
CHECK_CHANGED_FILES="$(cat "$E/changed.txt")" CARGO_BUILD_JOBS=1 RUST_TEST_THREADS=1 vepo check 1c393920946eb716d5039173fb21feab305dac1d94382dc491449bf7f47c5108
cd "$E";shasum -a 256 -c EVIDENCE.sha256
