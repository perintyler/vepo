#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/carry564.py" |diff - "$E/carry.log"
python3.13 -B "$E/oracle564.py" |diff - "$E/oracle.log"
python3.13 -B "$E/tiny564.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
