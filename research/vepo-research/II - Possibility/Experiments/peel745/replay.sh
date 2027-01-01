#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/truth745.py" |diff - "$E/tiny.log"
python3.13 -B "$E/peel745.py" |diff - "$E/scope.log"
python3.13 -B "$E/pins745.py" |diff - "$E/pins.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
