#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny816.py" |diff - "$E/tiny.log"
python3.13 -B "$E/panel816.py" |diff - "$E/main.log"
python3.13 -B "$E/brief816.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
