#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/audit610.py" |diff - "$E/audit.log"
python3.13 -B "$E/both610.py" |diff - "$E/both.log"
python3.13 -B "$E/tiny610.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
