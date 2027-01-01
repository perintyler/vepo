#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test854.py" |diff - "$E/test.log"
python3.13 -B "$E/pinned854.py" |diff - "$E/main.log"
python3.13 -B "$E/brief854.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
