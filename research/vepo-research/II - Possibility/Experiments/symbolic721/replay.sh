#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/sym721.py" |diff - "$E/scope.log"
python3.13 -B "$E/truth721.py" |diff - "$E/truth.log"
python3.13 -B "$E/control721.py" |diff - "$E/control.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
