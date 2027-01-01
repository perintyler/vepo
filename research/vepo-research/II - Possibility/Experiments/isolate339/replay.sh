#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny339.py" |diff - "$E/tiny.log"
python3.13 -B "$E/peel339.py" |diff - "$E/peel.log"
python3.13 -B "$E/isolate339.py" |diff - "$E/main.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
