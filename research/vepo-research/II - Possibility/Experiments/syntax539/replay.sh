#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/native539.py" |diff - "$E/main.log"
python3.13 -B "$E/tiny539.py" |diff - "$E/tiny.log"
python3.13 -B "$E/forced539.py" |diff - "$E/forced.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
