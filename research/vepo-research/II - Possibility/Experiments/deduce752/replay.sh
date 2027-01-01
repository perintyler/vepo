#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny752.py" |diff - "$E/tiny.log"
python3.13 -B "$E/deduce752.py" |diff - "$E/scope.log"
python3.13 -B "$E/check752.py" |diff - "$E/check.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
