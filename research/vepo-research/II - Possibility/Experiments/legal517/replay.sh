#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/fixed517.py" |diff - "$E/fixture.log"
python3.13 -B "$E/tinyfix.py" |diff - "$E/fixed.log"
python3.13 -B "$E/check517.py" |diff - "$E/main.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
