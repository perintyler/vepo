#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f;do cmp "$f" "$E/${f##*/}";done < "$E/changed.txt"
python3.13 -B research/possibility/detour.py |diff - "$E/native.log"
cmp "$E/native.log" "$E/stage.log"
python3.13 -B -m unittest discover -s research/possibility -v
CHECK_CHANGED_FILES="$(cat "$E/changed.txt")" CARGO_BUILD_JOBS=1 RUST_TEST_THREADS=1 vepo check 89d9984003a9b8cf4e9b18d53b825a21eb918e51556191f9e4b1d30270e7600e
cd "$E";shasum -a 256 -c EVIDENCE.sha256
