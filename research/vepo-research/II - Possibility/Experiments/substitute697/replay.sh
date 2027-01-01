#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/substitute697.py" |diff - "$E/main.log"
python3.13 -B "$E/accept697.py" |diff - "$E/accept.log"
python3.13 -B "$E/trim697.py" |diff - "$E/trim.log"
python3.13 -B "$E/joined697.py" |diff - "$E/joined.log"
python3.13 -B "$E/test697.py" |diff - "$E/test.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
