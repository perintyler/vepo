#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/trees798.py" |diff - "$E/main.log"
python3.13 -B "$E/real798.py" |diff - "$E/real.log"
python3.13 -B "$E/gaps798.py" |diff - "$E/gaps.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
