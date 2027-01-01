#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test760.py" |diff - "$E/tiny.log"
python3.13 -B "$E/reach760.py" |diff - "$E/reach.log"
python3.13 -B "$E/family760.py" |diff - "$E/family.log"
python3.13 -B "$E/boundary760.py" |diff - "$E/scope.log"
python3.13 -B "$E/pin760.py" |diff - "$E/pin.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
