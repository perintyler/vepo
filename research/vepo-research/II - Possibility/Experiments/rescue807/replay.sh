#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny807.py" |diff - "$E/tiny.log"
python3.13 -B "$E/rescue807.py" |diff - "$E/run.log"
python3.13 -B "$E/brief807.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
