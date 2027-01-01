#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/event642.py" |diff - "$E/event.log"
python3.13 -B "$E/lower642.py" |diff - "$E/lower.log"
python3.13 -B "$E/positive642.py" |diff - "$E/pos.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
