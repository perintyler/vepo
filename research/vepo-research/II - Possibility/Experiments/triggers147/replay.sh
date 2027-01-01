#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/triggers.py" |diff - "$E/first.log"
python3.13 -B "$E/split147.py" |diff - "$E/second.log"
python3.13 -B "$E/branch.py" |diff - "$E/third.log"
python3.13 -B "$E/audit147.py" |diff - "$E/fourth.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
