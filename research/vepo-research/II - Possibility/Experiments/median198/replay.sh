#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny198.py" |diff - "$E/tiny.log"
python3.13 -B "$E/real198.py" |diff - "$E/first.log"
python3.13 -B "$E/tinyvector198.py" |diff - "$E/control.log"
python3.13 -B "$E/allvector198.py" |diff - "$E/second.log"
python3.13 -B "$E/verify198.py" |diff - "$E/compare.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
