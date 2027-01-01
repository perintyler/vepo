#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d="$(mktemp -d "${TMPDIR%/}/layout116.XXXXXXXX")"
python3.13 -B "$E/layout.py" "$d"|diff - "$E/first.log"
python3.13 -B "$E/moves.py"|diff - "$E/second.log"
python3.13 -B "$E/check.py"|diff - "$E/third.log"
for tag in 021 402 513 604 615;do cmp "$E/$tag.json" "$d/$tag.json";done
cd "$E";shasum -a 256 -c EVIDENCE.sha256
