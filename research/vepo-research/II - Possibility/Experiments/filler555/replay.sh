#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/fill555.py" |diff - "$E/main.log"
python3.13 -B "$E/tiny555.py" |diff - "$E/tiny.log"
python3.13 -B "$E/exception555.py" |diff - "$E/exception.log"
python3.13 -B "$E/combined555.py" |diff - "$E/combined.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
