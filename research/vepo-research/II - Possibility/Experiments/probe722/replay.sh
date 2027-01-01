#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/probe722.py" |diff - "$E/scope.log"
python3.13 -B "$E/truth722.py" |diff - "$E/truth.log"
python3.13 -B "$E/ctrl722.py" |diff - "$E/ctrl.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
