#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
B="$(mktemp -d "$TMPDIR/control620.XXXXXX")"
export BUILD="$B"
set -eu
for spec in ground620 fields619 parse617; do
    if test "$spec" = ground620; then dest="$B"; elif test "$spec" = fields619; then dest="$B/field"; else dest="$B/call"; fi
    here="$E/../$spec"
    python3.13 -B "$here/pin617.py"
    CARGO_BUILD_BUILD_DIR="$dest/private" cargo build --manifest-path "$here/Cargo.toml" --offline --locked -j1 --target-dir "$dest"
    test -d "$dest/private"
    shasum -a 256 "$dest/debug/parse617"
done
du -sk "$B"
bash "$E/fixture.sh"
python3.13 -B "$E/data620.py" |diff - "$E/data.log"
cmp "$B/imports.json" "$E/imports.json"
python3.13 -B "$E/ground620.py" |diff - "$E/main.log"
python3.13 -B "$E/opt620.py" |diff - "$E/opt.log"
python3.13 -B "$E/audit620v.py" |diff - "$E/full.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
