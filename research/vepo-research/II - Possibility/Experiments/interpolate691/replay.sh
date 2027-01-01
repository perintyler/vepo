#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/interpolate691.py" |diff - "$E/main.log"
python3.13 -B "$E/check691.py" |diff - "$E/check.log"
python3.13 -B "$E/near691.py" |diff - "$E/near.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
