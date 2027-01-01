#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/front669.py" |diff - "$E/front.log"
python3.13 -B "$E/test669.py" |diff - "$E/test.log"
python3.13 -B "$E/native669.py" |diff - "$E/native.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
