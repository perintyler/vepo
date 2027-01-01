#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/check578.py" |diff - "$E/rough.log"
python3.13 -B "$E/tiny578.py" |diff - "$E/tiny.log"
python3.13 -B "$E/both578.py" |diff - "$E/both.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
