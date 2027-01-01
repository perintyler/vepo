#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/trade165.py" |diff - "$E/first.log"
python3.13 -B "$E/hull165.py" |diff - "$E/hull.log"
python3.13 -B "$E/verify165.py" |diff - "$E/checked.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
