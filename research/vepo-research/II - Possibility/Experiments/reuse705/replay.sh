#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/reuse705.py" |diff - "$E/main.log"
python3.13 -B "$E/stats705.py" |diff - "$E/stats.log"
python3.13 -B "$E/tiny705.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
