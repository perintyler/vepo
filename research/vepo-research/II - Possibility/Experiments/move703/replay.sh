#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/move703.py" |diff - "$E/main.log"
python3.13 -B "$E/tiny703.py" |diff - "$E/tiny.log"
python3.13 -B "$E/audit703.py" |diff - "$E/audit.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
