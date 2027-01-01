#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
B="$(mktemp -d "$TMPDIR/replay624.XXXXXX")"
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
python3.13 -B "$E/tiny624.py" |diff - "$E/tiny.log"
python3.13 -B "$E/driver624.py" |diff - "$E/main.log"
python3.13 -B "$E/reg_run624.py" |diff - "$E/reg.log"
python3.13 -B "$E/scope624.py" |diff - "$E/scope.log"
python3.13 -B "$E/p_run624.py" |diff - "$E/proof.log"
python3.13 -B "$E/audit624.py" |diff - "$E/audit.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
