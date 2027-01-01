#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/pivot382.py" |diff - "$E/main.log"
python3.13 -B "$E/packs382.py" |diff - "$E/packs.log"
python3.13 -B "$E/lower382.py" |diff - "$E/lower.log"
python3.13 -B "$E/check382.py" |diff - "$E/check.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
