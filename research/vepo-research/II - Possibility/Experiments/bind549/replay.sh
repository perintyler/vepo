#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/limited549.py" |diff - "$E/limited.log"
python3.13 -B "$E/refine549.py" |diff - "$E/main.log"
python3.13 -B "$E/verify549.py" |diff - "$E/verify.log"
python3.13 -B "$E/tiny549.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
