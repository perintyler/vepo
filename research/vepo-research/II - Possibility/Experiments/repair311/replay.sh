#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
tmp=$(mktemp -d "${TMPDIR:?}/repair311.XXXXXX")
python3.13 -B "$E/repair311.py" "$1" "$tmp" |diff - "$E/main.log"
for f in steps0.json route0.json;do cmp "$E/$f" "$tmp/$f";done
cd "$E";shasum -a 256 -c EVIDENCE.sha256
