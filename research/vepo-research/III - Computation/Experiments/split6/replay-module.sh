#!/bin/bash
# Run from an initialized Vepo workspace with the pinned child available.
set -euo pipefail
source_dir=$(dirname "$0")
scratch=$(mktemp -d "${TMPDIR:-/tmp}/observer-driver.XXXXXX")
trap 'rm -rf -- "$scratch"' EXIT
python3.13 -B - "$scratch" <<'PY'
import hashlib,json,subprocess,sys
from pathlib import Path
pin='9e5f871e9080bbb3145180dc1c81edb4c12f07603eefab921f212293927e6c5d'
file='crates/vepo-project/src/syntax/radix.rs'
row=json.loads(subprocess.check_output(['vepo','read',pin,file,'--json']))
assert row['delta_id']==pin and row['executable'] is False and row['path']==file
data=row['content'].encode()
assert hashlib.sha256(data).hexdigest()=='ba7b6c97e2d5027b12d8c54f519889a13d07d823b0169dafd8d62199e4cd6b14'
(Path(sys.argv[1])/'radix.rs').write_bytes(data)
PY
cp "$source_dir/txn.rs" "$scratch/"
rustc --edition 2021 --cfg test "$scratch/txn.rs" -o "$scratch/txn"
"$scratch/txn" | diff - "$source_dir/txn.log"
