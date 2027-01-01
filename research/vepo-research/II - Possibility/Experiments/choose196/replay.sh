#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/choose196.py" |diff - "$E/first.log"
python3.13 -B "$E/stress196.py" |diff - "$E/stress.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
