#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test840.py" |diff - "$E/test.log"
python3.13 -B "$E/panel840.py" |diff - "$E/main.log"
python3.13 -B "$E/brief840.py" |diff - "$E/brief.log"
python3.13 -B "$E/cross840.py" |diff - "$E/cross.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
