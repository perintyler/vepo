#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/bfs201.py" |diff - "$E/tiny.log"
python3.13 -B "$E/threshold201.py" |diff - "$E/first.log"
python3.13 -B "$E/adjacent201.py" |diff - "$E/second.log"
python3.13 -B "$E/recheck201.py" |diff - "$E/third.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
