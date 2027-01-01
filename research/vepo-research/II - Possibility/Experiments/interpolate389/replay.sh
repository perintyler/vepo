#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/facts389.py" |diff - "$E/facts.log"
python3.13 -B "$E/interpolate389.py" |diff - "$E/main.log"
python3.13 -B "$E/route389.py" |diff - "$E/route.log"
python3.13 -B "$E/tiny389.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
