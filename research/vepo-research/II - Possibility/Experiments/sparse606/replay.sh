#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/sparse606.py" |diff - "$E/main.log"
python3.13 -B "$E/network606.py" |diff - "$E/network.log"
python3.13 -B "$E/tiny606.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
