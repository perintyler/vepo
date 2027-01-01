#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/opt600.py" |diff - "$E/opt.log"
python3.13 -B "$E/tiny600.py" |diff - "$E/tiny.log"
python3.13 -B "$E/order600.py" |diff - "$E/order.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
