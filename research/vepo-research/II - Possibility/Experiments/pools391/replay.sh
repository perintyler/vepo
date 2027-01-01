#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/inspect391.py" |diff - "$E/inspect.log"
python3.13 -B "$E/pools391.py" |diff - "$E/main.log"
python3.13 -B "$E/sides391.py" |diff - "$E/sides.log"
python3.13 -B "$E/tiny391.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
