#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/image672.py" |diff - "$E/image.log"
python3.13 -B "$E/independent672.py" |diff - "$E/compare.log"
python3.13 -B "$E/inverse672.py" |diff - "$E/inverse.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
