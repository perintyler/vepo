#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
d="$(mktemp -d "${TMPDIR%/}/bucket114.XXXXXXXX")"
python3.13 -B "$E/order.py"|diff - "$E/first.log"
python3.13 -B "$E/orders.py"|diff - "$E/second.log"
python3.13 -B "$E/buckets.py" "$d"|diff - "$E/third.log"
for tag in 021 402 513 604 615;do cmp "$E/$tag.json" "$d/$tag.json";done
cd "$E";shasum -a 256 -c EVIDENCE.sha256
