#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/inspect350.py" |diff - "$E/inspect.log"
python3.13 -B "$E/lock350.py" |diff - "$E/main.log"
python3.13 -B "$E/check350.py" |diff - "$E/check.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
