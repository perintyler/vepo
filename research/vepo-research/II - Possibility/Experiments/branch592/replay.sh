#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/pre592.py" |diff - "$E/pre.log"
python3.13 -B "$E/mix592.py" |diff - "$E/main.log"
python3.13 -B "$E/cut592.py" |diff - "$E/cut.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
