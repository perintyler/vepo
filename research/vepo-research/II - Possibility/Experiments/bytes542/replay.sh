#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/again542.py" |diff - "$E/again.log"
python3.13 -B "$E/compare542.py" |diff - "$E/compare.log"
python3.13 -B "$E/pilot2.py" |diff - "$E/pilot.log"
python3.13 -B "$E/proj542.py" |diff - "$E/trial.log"
python3.13 -B "$E/winner542.py" |diff - "$E/main.log"
python3.13 -B "$E/cross542.py" |diff - "$E/cross.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
