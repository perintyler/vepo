#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/unp660.py" |diff - "$E/main.log"
python3.13 -B "$E/unpack660.py" |diff - "$E/extra.log"
python3.13 -B "$E/exact660.py" |diff - "$E/exact.log"
python3.13 -B "$E/control660.py" |diff - "$E/control.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
