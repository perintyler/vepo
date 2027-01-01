#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tests927.py" |diff - "$E/test.log"
python3.13 -B "$E/winner927.py" |diff - "$E/main.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
