#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
B="$(mktemp -d "$TMPDIR/parse617.XXXXXX")"
export BUILD="$B"
set -eu
python3.13 -B "$E/pin617.py"
cargo build --manifest-path "$E/Cargo.toml" --offline --locked -j1 --target-dir "$B"
du -sk "$B"
python3.13 -B "$E/extend617.py" |diff - "$E/main.log"
cmp "$B/parse.json" "$E/parse.json"
python3.13 -B "$E/pair617.py" |diff - "$E/pair.log"
python3.13 -B "$E/tiny617.py" |diff - "$E/tiny.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
