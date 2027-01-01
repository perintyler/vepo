#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/feasible387.py" |diff - "$E/feas.log"
python3.13 -B "$E/vector387.py" |diff - "$E/main.log"
python3.13 -B "$E/tiny387.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
