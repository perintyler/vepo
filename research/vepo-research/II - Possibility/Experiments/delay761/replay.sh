#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test761.py" |diff - "$E/tiny.log"
python3.13 -B "$E/delay761.py" |diff - "$E/scope.log"
python3.13 -B "$E/pins761.py" |diff - "$E/pin.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
