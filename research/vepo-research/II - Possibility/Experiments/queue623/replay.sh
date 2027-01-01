#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny623v.py" |diff - "$E/oracle.log"
python3.13 -B "$E/trial623.py" |diff - "$E/trial.log"
python3.13 -B "$E/check623.py" |diff - "$E/block.log"
python3.13 -B "$E/test623.py" |diff - "$E/test.log"
python3.13 -B "$E/solve623.py" |diff - "$E/solve.log"
python3.13 -B "$E/arc_run623.py" |diff - "$E/arc.log"
python3.13 -B "$E/trace623.py" |diff - "$E/trace.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
