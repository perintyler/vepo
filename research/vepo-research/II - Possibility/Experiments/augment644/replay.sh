#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/augment644.py" |diff - "$E/main.log"
python3.13 -B "$E/test644.py" |diff - "$E/test.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
