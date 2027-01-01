#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny301.py" |diff - "$E/tiny.log"
tmp=$(mktemp -d "${TMPDIR:?}/three301.XXXXXX")
python3.13 -B "$E/three301.py" "$1" "$tmp" |diff - "$E/main.log"
cd "$E"
for f in *.smt2 *.out;do cmp "$f" "$tmp/$f";done
shasum -a 256 -c EVIDENCE.sha256
