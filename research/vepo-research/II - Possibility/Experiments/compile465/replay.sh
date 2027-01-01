#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f; do cmp "$f" "$E/${f##*/}";done < "$E/changed.txt"
python3.13 -B research/possibility/spelling_compile.py --minimum-entries |diff - "$E/native.log"
cmp "$E/stage.log" "$E/native.log"
python3.13 -B research/possibility/spelling_compile.py | diff - "$E/default.log"
python3.13 -B research/possibility/spelling_compile.py --all-positions |diff - "$E/full.log"
python3.13 -B -m unittest discover -s research/possibility -v
CHECK_CHANGED_FILES="$(cat "$E/changed.txt")" CARGO_BUILD_JOBS=1 RUST_TEST_THREADS=1 vepo check 8c6dbf61bb3cd21ffcffc7c5aefe7182faad5efc5613627f55314cdcc2ebd8ee
cd "$E";shasum -a 256 -c EVIDENCE.sha256
