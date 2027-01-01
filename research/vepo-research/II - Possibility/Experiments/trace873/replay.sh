#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test873.py" |diff - "$E/test.log"
python3.13 -B "$E/trace873.py" |diff - "$E/main.log"
python3.13 -B "$E/summary873.py" |diff - "$E/summary.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
