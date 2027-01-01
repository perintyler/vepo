#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/image528.py" |diff - "$E/domain.log"
python3.13 -B "$E/static528.py" |diff - "$E/static.log"
python3.13 -B "$E/tiny528.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
