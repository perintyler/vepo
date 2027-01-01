#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test759.py" |diff - "$E/tiny.log"
python3.13 -B "$E/cut759.py" |diff - "$E/cut.log"
python3.13 -B "$E/separator759.py" |diff - "$E/scope.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
