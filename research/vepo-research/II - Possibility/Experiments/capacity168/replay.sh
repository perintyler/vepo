#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/capacity168.py" |diff - "$E/first.log"
python3.13 -B "$E/compare168.py" |diff - "$E/second.log"
python3.13 -B "$E/wider168.py" |diff - "$E/third.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
