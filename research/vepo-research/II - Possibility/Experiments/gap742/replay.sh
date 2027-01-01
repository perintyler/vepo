#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/conditional742.py" |diff - "$E/pins.log"
python3.13 -B "$E/inspect742.py" |diff - "$E/inspect.log"
python3.13 -B "$E/prove742.py" |diff - "$E/proof.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
