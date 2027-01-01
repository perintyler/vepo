#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/main711.py" |diff - "$E/main.log"
python3.13 -B "$E/tiny711.py" |diff - "$E/tiny.log"
python3.13 -B "$E/history711.py" |diff - "$E/history.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
