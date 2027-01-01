#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test784.py" |diff - "$E/tiny.log"
python3.13 -B "$E/narrow784.py" |diff - "$E/narrow.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
