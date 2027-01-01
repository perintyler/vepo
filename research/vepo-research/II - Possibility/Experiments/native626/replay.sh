#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/probe626.py" |diff - "$E/probe.log"
python3.13 -B "$E/split626.py" |diff - "$E/split.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
