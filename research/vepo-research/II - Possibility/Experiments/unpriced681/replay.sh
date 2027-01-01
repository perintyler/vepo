#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/unpriced681.py" |diff - "$E/main.log"
python3.13 -B "$E/compare681.py" |diff - "$E/compare.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
