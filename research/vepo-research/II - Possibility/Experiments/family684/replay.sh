#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/family684.py" |diff - "$E/main.log"
python3.13 -B "$E/verify684.py" |diff - "$E/verify.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
