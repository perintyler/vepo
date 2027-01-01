#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/repair638.py" |diff - "$E/main.log"
python3.13 -B "$E/double638.py" |diff - "$E/double.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
