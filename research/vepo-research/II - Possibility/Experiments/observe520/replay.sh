#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/fronts520.py" |diff - "$E/fronts.log"
python3.13 -B "$E/tiny520.py" |diff - "$E/tiny.log"
python3.13 -B "$E/proj520.py" |diff - "$E/projection.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
