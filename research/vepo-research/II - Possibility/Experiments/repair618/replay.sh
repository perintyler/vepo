#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/proof618.py" |diff - "$E/main.log"
python3.13 -B "$E/shift618.py" |diff - "$E/shift.log"
python3.13 -B "$E/core618.py" |diff - "$E/core.log"
python3.13 -B "$E/test618.py" |diff - "$E/test.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
