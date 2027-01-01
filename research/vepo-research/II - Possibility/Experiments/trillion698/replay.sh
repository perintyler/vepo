#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/verify698.py" |diff - "$E/verify.log"
python3.13 -B "$E/index698.py" |diff - "$E/index.log"
python3.13 -B "$E/extend698.py" |diff - "$E/extend.log"
python3.13 -B "$E/corners698.py" |diff - "$E/corners.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
