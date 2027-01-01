#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tracefix392.py" |diff - "$E/fixed.log"
python3.13 -B "$E/checked392.py" |diff - "$E/check.log"
python3.13 -B "$E/priority392.py" |diff - "$E/priority.log"
python3.13 -B "$E/split392.py" |diff - "$E/split.log"
python3.13 -B "$E/resolve392.py" |diff - "$E/resolve.log"
python3.13 -B "$E/confirm392.py" |diff - "$E/confirm.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
