#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/diagnose156.py" |diff - "$E/first.log"
python3.13 -B "$E/reduce156.py" |diff - "$E/second.log"
python3.13 -B "$E/forward156.py" |diff - "$E/fourth.log"
python3.13 -B "$E/check156.py" "$@" |diff - "$E/weights.json"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
