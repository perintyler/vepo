#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/repeat235.py" |diff - "$E/main.log"
python3.13 -B "$E/pin235.py" |diff - "$E/pin.log"
python3.13 -B "$E/check235.py" |diff - "$E/check.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
