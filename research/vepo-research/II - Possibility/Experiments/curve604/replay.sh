#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/curve604.py" |diff - "$E/main.log"
python3.13 -B "$E/switch604.py" |diff - "$E/switch.log"
python3.13 -B "$E/exact604.py" |diff - "$E/exact.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
