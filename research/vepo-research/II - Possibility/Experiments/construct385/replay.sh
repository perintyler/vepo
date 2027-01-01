#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/construct385.py" |diff - "$E/main.log"
python3.13 -B "$E/paths385.py" |diff - "$E/paths.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
