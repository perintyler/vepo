#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/block696.py" |diff - "$E/main.log"
python3.13 -B "$E/gate696.py" |diff - "$E/gate.log"
python3.13 -B "$E/joint696.py" |diff - "$E/joint.log"
python3.13 -B "$E/sample696.py" |diff - "$E/sample.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
