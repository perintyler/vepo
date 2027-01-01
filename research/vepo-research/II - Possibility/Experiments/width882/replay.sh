#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/outs882.py" |diff - "$E/outs.log"
python3.13 -B "$E/test882.py" |diff - "$E/test.log"
python3.13 -B "$E/width882.py" |diff - "$E/main.log"
python3.13 -B "$E/brief882.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
