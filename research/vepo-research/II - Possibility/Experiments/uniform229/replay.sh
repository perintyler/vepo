#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/structure229.py" |diff - "$E/structure.log"
python3.13 -B "$E/uniform229.py" |diff - "$E/main.log"
python3.13 -B "$E/close229.py" |diff - "$E/close.log"
python3.13 -B "$E/tiny229.py" |diff - "$E/tiny.log"
python3.13 -B "$E/pair229.py" |diff - "$E/pair.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
