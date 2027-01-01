#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/profile641.py" |diff - "$E/profile.log"
python3.13 -B "$E/cut641.py" |diff - "$E/main.log"
python3.13 -B "$E/topo641.py" |diff - "$E/topo.log"
python3.13 -B "$E/fixstat641.py"|diff - "$E/fixstat.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
