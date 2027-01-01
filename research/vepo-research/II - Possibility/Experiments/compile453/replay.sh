#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f; do cmp "$f" "$E/${f##*/}";done < "$E/changed.txt"
python3.13 -B research/possibility/spelling_compile.py |diff - "$E/native.log"
cmp "$E/stage.log" "$E/native.log"
python3.13 -B research/possibility/spelling_compile.py --all-positions |diff - "$E/allpos.log"
python3.13 -B -m unittest discover -s research/possibility -v
CHECK_CHANGED_FILES="$(cat "$E/changed.txt")" CARGO_BUILD_JOBS=1 RUST_TEST_THREADS=1 vepo check 4e16ad7820179649054ea5812f68ebe116d078973bb24596b70e3f5c462a1406
cd "$E";shasum -a 256 -c EVIDENCE.sha256
