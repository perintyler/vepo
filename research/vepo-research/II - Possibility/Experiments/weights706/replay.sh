#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/real706.py" |diff - "$E/main.log"
python3.13 -B "$E/recheck706.py" |diff - "$E/tiny.log"
python3.13 -B "$E/repair706.py" |diff - "$E/repair.log"
python3.13 -B "$E/stats706.py" |diff - "$E/stats.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
