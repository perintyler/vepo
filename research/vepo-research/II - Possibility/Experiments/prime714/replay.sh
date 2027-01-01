#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/main714.py" |diff - "$E/main.log"
python3.13 -B "$E/oracle714.py" |diff - "$E/oracle.log"
python3.13 -B "$E/local714.py" |diff - "$E/local.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
