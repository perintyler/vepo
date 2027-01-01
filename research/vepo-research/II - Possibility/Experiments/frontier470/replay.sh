#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f; do cmp "$f" "$E/${f##*/}";done < "$E/changed.txt"
python3.13 -B "$E/package470.py"|diff - "$E/spelling_frontier.json"
python3.13 -B research/possibility/spelling_compile.py --max-extra-probes 99 |diff - "$E/native.log"
cmp "$E/stage.log" "$E/native.log"
source "$E/env"
python3.13 -B "$E/stage470.py" "$1" --max-extra-probes 0 |diff - "$E/zero.log"
python3.13 -B "$E/stage470.py" "$1" --max-extra-probes 4 |diff - "$E/four.log"
python3.13 -B -m unittest discover -s research/possibility -v
CHECK_CHANGED_FILES="$(cat "$E/changed.txt")" CARGO_BUILD_JOBS=1 RUST_TEST_THREADS=1 vepo check 83e3d2f93718d64551a565424410cc55036c15ad7d7f86b82b4da80aa4203873
cd "$E";shasum -a 256 -c EVIDENCE.sha256
