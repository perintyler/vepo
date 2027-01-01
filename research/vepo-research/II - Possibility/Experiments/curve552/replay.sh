#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/memo552.py" |diff - "$E/memo.log"
python3.13 -B "$E/check552.py" |diff - "$E/check.log"
python3.13 -B "$E/audit552.py" |diff - "$E/audit.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
