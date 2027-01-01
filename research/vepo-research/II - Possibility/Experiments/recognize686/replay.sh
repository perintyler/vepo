#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/masks686.py" |diff - "$E/masks.log"
python3.13 -B "$E/check686.py" |diff - "$E/check.log"
python3.13 -B "$E/common686.py" |diff - "$E/common.log"
python3.13 -B "$E/cross686.py" |diff - "$E/cross.log"
python3.13 -B "$E/glue686.py" |diff - "$E/glue.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
