#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test736.py" |diff - "$E/test.log"
python3.13 -B "$E/final736.py" |diff - "$E/final.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
