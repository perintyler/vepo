#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/learn702.py" |diff - "$E/main.log"
python3.13 -B "$E/tiny702.py" |diff - "$E/tiny.log"
python3.13 -B "$E/stats702.py" |diff - "$E/stats.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
