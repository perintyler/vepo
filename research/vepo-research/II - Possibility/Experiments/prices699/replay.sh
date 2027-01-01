#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/prices699.py" |diff - "$E/main.log"
python3.13 -B "$E/sparse699.py" |diff - "$E/sparse.log"
python3.13 -B "$E/meet699.py" |diff - "$E/meet.log"
python3.13 -B "$E/tiny699.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
