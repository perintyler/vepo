#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test799.py" |diff - "$E/tiny.log"
python3.13 -B "$E/types799.py" |diff - "$E/scope.log"
python3.13 -B "$E/summary799.py" |diff - "$E/summary.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
