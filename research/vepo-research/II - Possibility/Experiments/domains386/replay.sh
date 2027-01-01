#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f;do cmp "$f" "$E/${f##*/}";done < "$E/changed.txt"
python3.13 -B research/possibility/routing_domains.py --ranks 0 1000000000000 --moves --allow 952 1024 |diff - "$E/native.log"
cmp "$E/native.log" "$E/stage.log"
python3.13 -B -m unittest discover -s research/possibility -v
CHECK_CHANGED_FILES="$(cat "$E/changed.txt")" CARGO_BUILD_JOBS=1 RUST_TEST_THREADS=1 vepo check ca99294fb2ac9407d3e90a1a63e49cd72027902ddbd7a84055e4b173020833f4
cd "$E";shasum -a 256 -c EVIDENCE.sha256
