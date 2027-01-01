#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test219.py" |diff - "$E/initial.log"
python3.13 -B "$E/cert219.py" |diff - "$E/cert.log"
python3.13 -B "$E/tiny219.py" |diff - "$E/tiny.log"
python3.13 -B "$E/last219.py" |diff - "$E/third.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
