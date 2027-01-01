#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny296.py" |diff - "$E/tiny.log"
tmp=$(mktemp -d "${TMPDIR:?}/regroup296.XXXXXX")
python3.13 -B "$E/regroup296.py" "$1" "$tmp" |diff - "$E/main.log"
for f in "$E"/*.smt2 "$E"/*.out;do cmp "$f" "$tmp/${f##*/}";done
cd "$E";shasum -a 256 -c EVIDENCE.sha256
