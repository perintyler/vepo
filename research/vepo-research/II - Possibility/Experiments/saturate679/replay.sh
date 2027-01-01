#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/saturate679.py" |diff - "$E/main.log"
python3.13 -B "$E/strong679.py" |diff - "$E/strong.log"
python3.13 -B "$E/ablate679.py" |diff - "$E/ablate.log"
python3.13 -B "$E/partial679.py" |diff - "$E/partial.log"
python3.13 -B "$E/direct679.py" |diff - "$E/direct.log"
python3.13 -B "$E/tiny679.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
