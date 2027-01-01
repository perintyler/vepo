#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test845.py" |diff - "$E/test.log"
python3.13 -B "$E/couple845.py" |diff - "$E/main.log"
python3.13 -B "$E/brief845.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
