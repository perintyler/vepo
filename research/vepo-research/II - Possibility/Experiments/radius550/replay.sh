#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/fast550.py" |diff - "$E/fast.log"
python3.13 -B "$E/check550.py" |diff - "$E/check.log"
python3.13 -B "$E/tiny550.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
