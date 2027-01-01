#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/check260.py" |diff - "$E/check.log"
python3.13 -B "$E/near260.py" |diff - "$E/near.log"
python3.13 -B "$E/cert260.py" |diff - "$E/cert.log"
python3.13 -B "$E/fixed260.py" |diff - "$E/final.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
