#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test763.py" |diff - "$E/tiny.log"
python3.13 -B "$E/spectrum763.py" |diff - "$E/scope.log"
python3.13 -B "$E/pin763.py" |diff - "$E/pin.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
