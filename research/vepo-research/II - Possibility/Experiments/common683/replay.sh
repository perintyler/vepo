#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/common683.py" |diff - "$E/main.log"
python3.13 -B "$E/verify683.py" |diff - "$E/verify.log"
python3.13 -B "$E/restore683.py" |diff - "$E/restore.log"
python3.13 -B "$E/tiny683.py" |diff - "$E/tiny.log"
python3.13 -B "$E/explicit683.py" |diff - "$E/explicit.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
