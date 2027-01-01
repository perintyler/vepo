#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/glued687.py" |diff - "$E/main.log"
python3.13 -B "$E/cut687.py" |diff - "$E/cut.log"
python3.13 -B "$E/branch687.py" |diff - "$E/branch.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
