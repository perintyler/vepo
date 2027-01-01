#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/run628.py" |diff - "$E/main.log"
python3.13 -B "$E/cross628.py" |diff - "$E/cross.log"
python3.13 -B "$E/ind628.py" |diff - "$E/ind.log"
python3.13 -B "$E/fast628.py" |diff - "$E/fast.log"
python3.13 -B "$E/cond628.py" |diff - "$E/cond.log"
python3.13 -B "$E/grow628.py" |diff - "$E/grow.log"
python3.13 -B "$E/twins628.py" |diff - "$E/twins.log"
python3.13 -B "$E/again628.py" |diff - "$E/again.log"
python3.13 -B "$E/valid628.py" |diff - "$E/valid.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
