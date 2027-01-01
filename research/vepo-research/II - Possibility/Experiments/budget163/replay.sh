#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/budget163.py" |diff - "$E/first.log"
python3.13 -B "$E/verify163.py" |diff - "$E/second.log"
python3.13 -B "$E/approx163.py" |diff - "$E/third.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
