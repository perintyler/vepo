#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/fresh662.py" |diff - "$E/fresh.log"
python3.13 -B "$E/batch662.py" |diff - "$E/batch.log"
python3.13 -B "$E/audit662.py" |diff - "$E/audit.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
