#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/support667.py" |diff - "$E/support.log"
python3.13 -B "$E/nearest667.py" |diff - "$E/nearest.log"
python3.13 -B "$E/verify667.py" |diff - "$E/verify.log"
python3.13 -B "$E/totals667.py" |diff - "$E/totals.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
