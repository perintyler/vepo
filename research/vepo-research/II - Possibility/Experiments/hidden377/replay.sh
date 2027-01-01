#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/problem377.py" |diff - "$E/instance.log"
python3.13 -B "$E/hidden377.py" |diff - "$E/main.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
