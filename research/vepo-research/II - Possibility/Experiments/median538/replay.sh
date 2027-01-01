#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/inspect538.py" |diff - "$E/inspect.log"
python3.13 -B "$E/median538.py" |diff - "$E/main.log"
python3.13 -B "$E/tiny538.py" |diff - "$E/tiny.log"
python3.13 -B "$E/witness538.py" |diff - "$E/witness.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
