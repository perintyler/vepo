#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test858.py" |diff - "$E/test.log"
python3.13 -B "$E/routable858.py" |diff - "$E/main.log"
python3.13 -B "$E/brief858.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
