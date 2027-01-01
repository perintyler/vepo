#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/pair708.py" |diff - "$E/pair.log"
python3.13 -B "$E/verify708.py" |diff - "$E/verify.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
