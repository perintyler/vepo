#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/local685.py" |diff - "$E/local.log"
python3.13 -B "$E/inner685.py" |diff - "$E/inner.log"
python3.13 -B "$E/outer685.py" |diff - "$E/outer.log"
python3.13 -B "$E/extend685.py" |diff - "$E/extend.log"
python3.13 -B "$E/join685.py" |diff - "$E/join.log"
python3.13 -B "$E/witness685.py" |diff - "$E/witness.log"
python3.13 -B "$E/tiny685.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
