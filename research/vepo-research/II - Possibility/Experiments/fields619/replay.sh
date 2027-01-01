#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
B="$(mktemp -d "$TMPDIR/fields619.XXXXXX")"
export BUILD="$B"
set -eu
python3.13 -B "$E/pin617.py"
cargo build --manifest-path "$E/Cargo.toml" --offline --locked -j1 --target-dir "$B"
du -sk "$B"
python3.13 -B "$E/data619.py" |diff - "$E/data.log"
cmp "$B/fields.json" "$E/fields.json"
python3.13 -B "$E/fields619.py" |diff - "$E/main.log"
python3.13 -B "$E/opt619.py" |diff - "$E/opt.log"
python3.13 -B "$E/split619.py" |diff - "$E/split.log"
python3.13 -B "$E/bound619.py" |diff - "$E/bound.log"
python3.13 -B "$E/verify619.py" |diff - "$E/verify.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
