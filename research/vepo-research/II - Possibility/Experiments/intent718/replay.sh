#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/inspect718.py" |diff - "$E/scope.log"
python3.13 -B "$E/truth718.py" |diff - "$E/truth.log"
python3.13 -B "$E/pinned718.py" |diff - "$E/control.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
