#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/scope541.py" |diff - "$E/scope.log"
python3.13 -B "$E/joint541.py" |diff - "$E/main.log"
python3.13 -B "$E/tiny541.py" |diff - "$E/tiny.log"
python3.13 -B "$E/freq541.py" |diff - "$E/freq.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
