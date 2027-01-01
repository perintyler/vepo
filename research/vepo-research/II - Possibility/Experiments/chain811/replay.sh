#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/diag811.py" |diff - "$E/diag.log"
python3.13 -B "$E/tiny811.py" |diff - "$E/tiny.log"
python3.13 -B "$E/chain811.py" |diff - "$E/main.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
