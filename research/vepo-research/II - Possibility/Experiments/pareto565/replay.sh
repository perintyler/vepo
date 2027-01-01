#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/gen565.py" |diff - "$E/tables.log"
python3.13 -B "$E/proof565.py" |diff - "$E/main.log"
python3.13 -B "$E/only565.py" |diff - "$E/only.log"
python3.13 -B "$E/verify565.py" |diff - "$E/verify.log"
python3.13 -B "$E/tiny565.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
