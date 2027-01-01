#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/basis384.py" |diff - "$E/main.log"
python3.13 -B "$E/proof384.py" |diff - "$E/proof.log"
python3.13 -B "$E/dual384.py" |diff - "$E/dual.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
