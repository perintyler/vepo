#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/bfs194.py" |diff - "$E/tiny.log"
python3.13 -B "$E/real194.py" |diff - "$E/first.log"
python3.13 -B "$E/width194.py" |diff - "$E/stress.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
