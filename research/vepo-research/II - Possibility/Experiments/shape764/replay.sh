#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test764.py" |diff - "$E/tiny.log"
python3.13 -B "$E/deep764.py" |diff - "$E/scope.log"
python3.13 -B "$E/pin764.py" |diff - "$E/pin.log"
python3.13 -B "$E/shape764.py" |diff - "$E/shape.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
