#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/orient688.py" |diff - "$E/main.log"
python3.13 -B "$E/small688.py" |diff - "$E/small.log"
python3.13 -B "$E/tiny688.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
