#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/probe217.py" |diff - "$E/probe.log"
python3.13 -B "$E/menu217.py" |diff - "$E/main.log"
python3.13 -B "$E/audit217.py" |diff - "$E/audit.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
