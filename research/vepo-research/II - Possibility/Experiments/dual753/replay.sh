#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/all753.py" |diff - "$E/uniform.log"
python3.13 -B "$E/tiny753.py" |diff - "$E/tiny.log"
python3.13 -B "$E/dual753.py" |diff - "$E/dual.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
