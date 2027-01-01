#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/dom648.py" |diff - "$E/main.log"
python3.13 -B "$E/ablate648.py" |diff - "$E/ablate.log"
python3.13 -B "$E/verify648.py" |diff - "$E/check.log"
python3.13 -B "$E/compare648.py" |diff - "$E/witness.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
