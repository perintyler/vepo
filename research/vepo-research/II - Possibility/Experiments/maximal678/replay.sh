#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/maximal678.py" |diff - "$E/main.log"
python3.13 -B "$E/sub678.py" |diff - "$E/sub.log"
python3.13 -B "$E/cert678.py" |diff - "$E/cert.log"
python3.13 -B "$E/weak678.py" |diff - "$E/weak.log"
python3.13 -B "$E/base678.py" |diff - "$E/base.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
