#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/cross602.py" |diff - "$E/main.log"
python3.13 -B "$E/blocks602.py" |diff - "$E/blocks.log"
python3.13 -B "$E/map602.py" |diff - "$E/map.log"
python3.13 -B "$E/lim602.py" |diff - "$E/lim.log"
python3.13 -B "$E/tiny602.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
