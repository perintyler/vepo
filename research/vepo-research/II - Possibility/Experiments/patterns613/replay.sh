#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny613.py" |diff - "$E/tiny.log"
python3.13 -B "$E/confirm613.py" |diff - "$E/confirm.log"
python3.13 -B "$E/auto613.py" |diff - "$E/auto.log"
python3.13 -B "$E/check613.py" |diff - "$E/check.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
