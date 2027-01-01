#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
tmp=$(mktemp -d "${TMPDIR:?}/bytes303.XXXXXX")
python3.13 -B "$E/bytes303.py" "$1" "$tmp" |diff - "$E/main.log"
cmp "$E/route.json" "$tmp/route.json"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
