#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/check675.py" |diff - "$E/main.log"
python3.13 -B "$E/cached675.py" |diff - "$E/cache.log"
python3.13 -B "$E/tiny675.py" |diff - "$E/tiny.log"
python3.13 -B "$E/flat675.py" |diff - "$E/flat.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
