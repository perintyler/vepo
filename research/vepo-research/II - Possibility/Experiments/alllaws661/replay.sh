#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/checked661.py" |diff - "$E/baseline.log"
python3.13 -B "$E/cut661.py" |diff - "$E/cuts.log"
python3.13 -B "$E/part661.py" |diff - "$E/part.log"
python3.13 -B "$E/rival661.py" |diff - "$E/rival.log"
python3.13 -B "$E/nav661.py" |diff - "$E/nav.log"
python3.13 -B "$E/tiny661.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
