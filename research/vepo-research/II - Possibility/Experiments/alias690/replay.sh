#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/alias690.py" |diff - "$E/main.log"
python3.13 -B "$E/reduce690.py" |diff - "$E/reduce.log"
python3.13 -B "$E/necessary690.py" |diff - "$E/necessary.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
