#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/fan558.py" |diff - "$E/main.log"
python3.13 -B "$E/tiny558.py" |diff - "$E/tiny.log"
python3.13 -B "$E/units558.py" |diff - "$E/units.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
