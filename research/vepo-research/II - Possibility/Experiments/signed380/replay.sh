#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/signed380.py" |diff - "$E/main.log"
python3.13 -B "$E/tiny380.py" |diff - "$E/tiny.log"
python3.13 -B "$E/adapt380.py" |diff - "$E/adapt.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
