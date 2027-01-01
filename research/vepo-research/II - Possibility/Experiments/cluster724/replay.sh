#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/diag724.py" |diff - "$E/scope.log"
python3.13 -B "$E/truth724.py" |diff - "$E/truth.log"
python3.13 -B "$E/split724.py" |diff - "$E/split.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
