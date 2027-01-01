#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/audit258.py" |diff - "$E/audit.log"
python3.13 -B "$E/tiny258.py" | diff - "$E/tiny.log"
python3.13 -B "$E/geodesic258.py" "$@" |diff - "$E/main.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
