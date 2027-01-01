#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/search649.py" |diff - "$E/main.log"
python3.13 -B "$E/test649.py" |diff - "$E/tiny.log"
python3.13 -B "$E/hybrid649.py" |diff - "$E/hybrid.log"
python3.13 -B "$E/trial649.py" |diff - "$E/trial.log"
python3.13 -B "$E/ties649.py" |diff - "$E/ties.log"
python3.13 -B "$E/witness649.py" |diff - "$E/witness.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
