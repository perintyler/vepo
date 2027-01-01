#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/main713.py" |diff - "$E/main.log"
python3.13 -B "$E/check713.py" |diff - "$E/check.log"
python3.13 -B "$E/limits713.py" |diff - "$E/limits.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
