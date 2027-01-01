#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny315.py" |diff - "$E/tiny.log"
tmp=$(mktemp -d "${TMPDIR:?}/payload315.XXXXXX")
python3.13 -B "$E/payload315.py" "$1" "$tmp" |diff - "$E/main.log"
cd "$E"
for f in steps.json route.json;do cmp "$f" "$tmp/$f";done
shasum -a 256 -c EVIDENCE.sha256
