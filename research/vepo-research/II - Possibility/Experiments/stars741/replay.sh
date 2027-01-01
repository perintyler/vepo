#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/full741.py" |diff - "$E/main.log"
python3.13 -B "$E/factor741.py" |diff - "$E/factor.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
