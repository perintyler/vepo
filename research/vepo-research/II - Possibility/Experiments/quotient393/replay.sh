#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/quotient393.py" |diff - "$E/main.log"
python3.13 -B "$E/bound393.py" |diff - "$E/bound.log"
python3.13 -B "$E/tiny393.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
