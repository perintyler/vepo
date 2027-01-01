#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/count383.py" |diff - "$E/main.log"
python3.13 -B "$E/tiny383.py" |diff - "$E/tiny.log"
python3.13 -B "$E/rival383.py" |diff - "$E/rival.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
