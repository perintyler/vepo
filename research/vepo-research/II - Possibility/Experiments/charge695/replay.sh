#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/charge695.py" |diff - "$E/main.log"
python3.13 -B "$E/pack695.py" |diff - "$E/pack.log"
python3.13 -B "$E/multi695.py" |diff - "$E/multi.log"
python3.13 -B "$E/adverse695.py" |diff - "$E/adverse.log"
python3.13 -B "$E/triple695.py" |diff - "$E/triple.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
