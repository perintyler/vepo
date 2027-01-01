#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/shape206.py" |diff - "$E/first.log"
python3.13 -B "$E/joint206.py" |diff - "$E/second.log"
python3.13 -B "$E/renamed206.py" |diff - "$E/control.log"
python3.13 -B "$E/drop206.py" |diff - "$E/third.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
