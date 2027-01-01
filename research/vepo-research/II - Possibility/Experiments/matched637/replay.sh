#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/matched637.py" |diff - "$E/main.log"
python3.13 -B "$E/stats637.py" |diff - "$E/stats.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
