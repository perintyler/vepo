#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f;do cmp "$f" "$E/${f##*/}";done < "$E/changed.txt"
python3.13 -B research/possibility/optimal_detour.py |diff - "$E/native.log"
cmp "$E/native.log" "$E/stage.log"
python3.13 -B -m unittest discover -s research/possibility -v
CHECK_CHANGED_FILES="$(cat "$E/changed.txt")" CARGO_BUILD_JOBS=1 RUST_TEST_THREADS=1 vepo check 1b1ca6c3cc6c02549853c0cb05519d2b61407d635fa4953fe5836e8fbdc11c07
cd "$E";shasum -a 256 -c EVIDENCE.sha256
