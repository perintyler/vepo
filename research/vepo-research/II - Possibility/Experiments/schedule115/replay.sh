#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d="$(mktemp -d "${TMPDIR%/}/schedule115.XXXXXXXX")"
python3.13 -B "$E/chain.py" "$d"|diff - "$E/first.log"
python3.13 -B "$E/last.py"|diff - "$E/second.log"
python3.13 -B "$E/mincut.py"|diff - "$E/third.log"
python3.13 -B "$E/verify.py" "$d"|diff - "$E/check.log"
for tag in 021 402 513 604 615;do cmp "$E/$tag.json" "$d/$tag.json";cmp "$E/${tag}best.json" "$d/${tag}best.json";done
cd "$E";shasum -a 256 -c EVIDENCE.sha256
