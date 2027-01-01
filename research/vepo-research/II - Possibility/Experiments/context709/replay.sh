#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/inspect709.py" |diff - "$E/inspect.log"
python3.13 -B "$E/synth709.py" |diff - "$E/synth.log"
python3.13 -B "$E/fast709.py" |diff - "$E/fast.log"
python3.13 -B "$E/cert709.py" |diff - "$E/cert.log"
python3.13 -B "$E/filtered709.py" |diff - "$E/filtered.log"
python3.13 -B "$E/common709.py" |diff - "$E/common.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
