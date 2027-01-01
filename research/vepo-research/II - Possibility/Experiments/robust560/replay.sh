#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/rob560.py" |diff - "$E/main.log"
python3.13 -B "$E/tiny560.py" |diff - "$E/tiny.log"
python3.13 -B "$E/twins560.py" |diff - "$E/twins.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
