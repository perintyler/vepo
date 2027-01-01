#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/shift694.py" |diff - "$E/main.log"
python3.13 -B "$E/grow694.py" |diff - "$E/grow.log"
python3.13 -B "$E/sample694.py" |diff - "$E/sample.log"
python3.13 -B "$E/local694.py" |diff - "$E/local.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
