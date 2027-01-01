#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/signatures.py" |diff - "$E/first.log"
python3.13 -B "$E/shifts.py" |diff - "$E/second.log"
python3.13 -B "$E/columns.py" |diff - "$E/third.log"
python3.13 -B "$E/pack.py" |diff - "$E/fourth.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
