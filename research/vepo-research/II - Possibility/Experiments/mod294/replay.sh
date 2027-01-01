#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/mod294.py" "$1" |diff - "$E/main.log"
CACHE294="$1" python3.13 -B "$E/native294.py" |diff - "$E/final.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
