#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d="$(mktemp -d "${TMPDIR%/}/blocks121.XXXXXXXX")"
python3.13 -B "$E/blocks.py" "$d"|diff - "$E/static.log"
python3.13 -B "$E/exact.py" "$d"|diff - "$E/exact.log"
for p in "$E/"*static.json "$E/"*exact.json;do cmp "$p" "$d/${p##*/}";done
cd "$E";shasum -a 256 -c EVIDENCE.sha256
