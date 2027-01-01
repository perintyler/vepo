#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/small.py" |diff - "$E/first.log"
python3.13 -B "$E/quotient.py" |diff - "$E/second.log"
python3.13 -B "$E/induced.py" |diff - "$E/third.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
