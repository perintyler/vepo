#!/bin/bash
# Run from an initialized Vepo workspace with the pinned child available.
set -euo pipefail
source_dir=$(dirname "$0")
scratch=$(mktemp -d "${TMPDIR:-/tmp}/observer-driver.XXXXXX")
trap 'rm -rf -- "$scratch"' EXIT
python3.13 -B - "$scratch" <<'PY'
import hashlib,json,subprocess,sys
from pathlib import Path
pin='032e5858cd0d32d2ecaa2ce7960c9af6838d1e6a981d3d853c7404983cb66a53'
file='crates/vepo-project/src/syntax/radix.rs'
row=json.loads(subprocess.check_output(['vepo','read',pin,file,'--json']))
assert row['delta_id']==pin and row['executable'] is False and row['path']==file
data=row['content'].encode()
assert hashlib.sha256(data).hexdigest()=='c795dfae5a62dc11010d8fcf03e03a1af11b1a5a6a600aab07b7637bb41c2128'
(Path(sys.argv[1])/'radix.rs').write_bytes(data)
PY
cp "$source_dir/rollback.rs" "$scratch/"
rustc --edition 2021 --cfg test "$scratch/rollback.rs" -o "$scratch/rollback"
"$scratch/rollback" | diff - "$source_dir/rollback.log"
