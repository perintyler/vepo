#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/ret573.py" |diff - "$E/main.log"
python3.13 -B "$E/fixed573.py" |diff - "$E/fixed.log"
python3.13 -B "$E/probe573.py" |diff - "$E/probe.log"
python3.13 -B "$E/dual573.py" |diff - "$E/dual.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
