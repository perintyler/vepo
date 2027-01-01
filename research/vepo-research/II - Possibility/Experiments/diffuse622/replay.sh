#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny622.py" |diff - "$E/tiny.log"
python3.13 -B "$E/run622.py" |diff - "$E/main.log"
python3.13 -B "$E/try622.py" |diff - "$E/try.log"
python3.13 -B "$E/cross622.py" |diff - "$E/cross.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
