#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env2"
python3.13 -B "$E/flow.py" |diff - "$E/second.log"
python3.13 -B "$E/density.py" |diff - "$E/third.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
