#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/gate591.py" |diff - "$E/main.log"
python3.13 -B "$E/rfix591.py" |diff - "$E/fixed.log"
python3.13 -B "$E/all591.py" |diff - "$E/six.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
