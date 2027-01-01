#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/midpoint398.py" |diff - "$E/main.log"
python3.13 -B "$E/oracle398.py" |diff - "$E/oracle.log"
python3.13 -B "$E/counter398.py" |diff - "$E/counter.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
