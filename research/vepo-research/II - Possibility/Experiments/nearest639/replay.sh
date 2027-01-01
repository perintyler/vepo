#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/nearest639.py" |diff - "$E/main.log"
python3.13 -B "$E/test639.py" |diff - "$E/test.log"
python3.13 -B "$E/challenge639.py" |diff - "$E/challenge.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
