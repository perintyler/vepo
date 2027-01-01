#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/overlap723.py" |diff - "$E/scope.log"
python3.13 -B "$E/truth723.py" |diff - "$E/truth.log"
python3.13 -B "$E/read723.py" |diff - "$E/stats.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
