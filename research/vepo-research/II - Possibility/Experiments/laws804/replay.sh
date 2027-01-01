#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny804.py" |diff - "$E/fixed.log"
python3.13 -B "$E/panel804.py" |diff - "$E/panel.log"
python3.13 -B "$E/brief804.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
