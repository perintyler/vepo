#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
while read -r f;do cmp "$f" "$E/${f##*/}";done < "$E/changed.txt"
for opt in '' '--older';do
python3.13 -B research/possibility/watch_family.py $opt --rust |cmp - "$E/candidate$opt.rs"
cmp "$E/candidate$opt.rs" "$E/native$opt.rs"
cmp "$E/candidate$opt.log" "$E/native$opt.log"
done
source "$E/env"
python3.13 -B "$E/rust409.py" "$@"|diff - "$E/rust.log"
python3.13 -B -m unittest discover -s research/possibility -v
CHECK_CHANGED_FILES="$(cat "$E/changed.txt")" CARGO_BUILD_JOBS=1 RUST_TEST_THREADS=1 vepo check 77fad1fbfe9c758013db4a65e214557ae4f80b6238f45f34abd19f1b415d3399
cd "$E";shasum -a 256 -c EVIDENCE.sha256
