#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny255.py" |diff - "$E/tiny.log"
for n in 0 1; do python3.13 -B "$E/front255.py" $n |diff - "$E/$n.log";done
python3.13 -B "$E/summary255.py" |diff - "$E/summary.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
