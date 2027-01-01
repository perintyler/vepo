#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/names547.py" |diff - "$E/main.log"
python3.13 -B "$E/tiny547.py" |diff - "$E/tiny.log"
python3.13 -B "$E/all547.py" |diff - "$E/all.log"
python3.13 -B "$E/example547.py" |diff - "$E/example.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
