#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test825.py" |diff - "$E/test.log"
python3.13 -B "$E/width825.py" |diff - "$E/main.log"
python3.13 -B "$E/brief825.py" |diff - "$E/brief.log"
python3.13 -B "$E/sharp825.py" |diff - "$E/sharp.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
