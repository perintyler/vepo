#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/check655.py" |diff - "$E/main.log"
python3.13 -B "$E/verify655.py" |diff - "$E/verify.log"
python3.13 -B "$E/compare655.py" |diff - "$E/comparison.log"
python3.13 -B "$E/tiny655.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
