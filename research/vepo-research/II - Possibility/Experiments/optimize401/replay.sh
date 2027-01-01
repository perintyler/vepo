#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f;do cmp "$f" "$E/${f##*/}";done < "$E/changed.txt"
python3.13 -B research/possibility/minimum_route.py |diff - "$E/native.log"
python3.13 -B research/possibility/minimum_route.py --ranks 0 1000000000000 --moves |diff - "$E/pair.log"
cmp "$E/native.log" "$E/stage.log"
python3.13 -B -m unittest discover -s research/possibility -v
CHECK_CHANGED_FILES="$(cat "$E/changed.txt")" CARGO_BUILD_JOBS=1 RUST_TEST_THREADS=1 vepo check 38411a692074e8624eeef7be1f68ae441224bb1ed66555e6b38a81cd038b8f1f
cd "$E";shasum -a 256 -c EVIDENCE.sha256
