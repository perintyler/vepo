#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/probe540.py" |diff - "$E/probe.log"
python3.13 -B "$E/repair540.py" |diff - "$E/main.log"
python3.13 -B "$E/tiny540.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
