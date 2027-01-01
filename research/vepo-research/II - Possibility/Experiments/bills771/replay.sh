#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test771.py" |diff - "$E/tiny.log"
python3.13 -B "$E/scope771.py" |diff - "$E/scope.log"
python3.13 -B "$E/audit771.py" |diff - "$E/audit.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
