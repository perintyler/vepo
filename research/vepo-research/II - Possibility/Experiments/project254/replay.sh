#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny254.py" |diff - "$E/tiny.log"
for n in 0 1; do python3.13 -B "$E/project254.py" $n |diff - "$E/$n.log";done
cd "$E";shasum -a 256 -c EVIDENCE.sha256
