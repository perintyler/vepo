#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/search236.py" |diff - "$E/tiny.log"
python3.13 -B "$E/seam236.py" |diff - "$E/main.log"
python3.13 -B "$E/family236.py" |diff - "$E/family.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
