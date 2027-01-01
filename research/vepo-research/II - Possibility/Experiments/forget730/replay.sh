#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/pilot730.py" |diff - "$E/pilot.log"
python3.13 -B "$E/truth730.py" |diff - "$E/truth.log"
python3.13 -B "$E/subs730.py" |diff - "$E/scope.log"
python3.13 -B "$E/tiny730.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
