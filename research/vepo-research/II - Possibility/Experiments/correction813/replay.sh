#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny813.py" |diff - "$E/tiny.log"
python3.13 -B "$E/correction813.py" |diff - "$E/main.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
