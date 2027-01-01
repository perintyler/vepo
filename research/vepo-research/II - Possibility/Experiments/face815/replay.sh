#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny815.py" |diff - "$E/tiny.log"
python3.13 -B "$E/panel815.py" |diff - "$E/main.log"
python3.13 -B "$E/brief815.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
