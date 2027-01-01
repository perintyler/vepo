#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny838.py" |diff - "$E/tiny.log"
python3.13 -B "$E/ablate838.py" |diff - "$E/main.log"
python3.13 -B "$E/brief838.py" |diff - "$E/brief.log"
python3.13 -B "$E/outer838.py" |diff - "$E/exact.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
