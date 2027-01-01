#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/multi243.py" "$@" |diff - "$E/shape.log"
python3.13 -B "$E/solve243.py" "$@" |diff - "$E/main.log"
python3.13 -B "$E/tiny243.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
