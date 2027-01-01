#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/candidates.py" |diff - "$E/first.log"
python3.13 -B "$E/paired.py" |diff - "$E/second.log"
python3.13 -B "$E/control.py" |diff - "$E/third.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
