#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/vio590.py" |diff - "$E/main.log"
python3.13 -B "$E/trace590.py" |diff - "$E/trace.log"
python3.13 -B "$E/tiny590.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
