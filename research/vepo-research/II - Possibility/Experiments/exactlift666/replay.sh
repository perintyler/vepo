#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/build666.py" |diff - "$E/build.log"
python3.13 -B "$E/sample666.py" |diff - "$E/sample.log"
python3.13 -B "$E/queue666.py" |diff - "$E/queue.log"
python3.13 -B "$E/toy666.py" |diff - "$E/toy.log"
python3.13 -B "$E/lean666.py" |diff - "$E/lean.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
