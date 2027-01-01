#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/shape259.py" |diff - "$E/shape.log"
python3.13 -B "$E/radius259.py" |diff - "$E/main.log"
python3.13 -B "$E/boundary259.py" |diff - "$E/boundary.log"
python3.13 -B "$E/free259.py" |diff - "$E/free.log"
python3.13 -B "$E/joint259.py" |diff - "$E/joint.log"
python3.13 -B "$E/gap259.py" |diff - "$E/gap.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
