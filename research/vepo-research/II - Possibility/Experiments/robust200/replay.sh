#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/choices200.py" |diff - "$E/first.log"
python3.13 -B "$E/tiny200.py" |diff - "$E/tiny.log"
python3.13 -B "$E/lower200.py" |diff - "$E/extra.log"
python3.13 -B "$E/cert200.py" |diff - "$E/cert.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
