#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/refine674.py" |diff - "$E/main.log"
python3.13 -B "$E/tiny674.py" |diff - "$E/tiny.log"
python3.13 -B "$E/check674.py" |diff - "$E/check.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
