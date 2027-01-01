#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/peel926.py" |diff - "$E/main.log"
python3.13 -B "$E/summary926.py" |diff - "$E/brief.log"
python3.13 -B "$E/pivot926.py" |diff - "$E/pivot.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
