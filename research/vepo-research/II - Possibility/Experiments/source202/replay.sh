#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/bridge202.py" |diff - "$E/first.log"
python3.13 -B "$E/extract202.py" |diff - "$E/second.log"
python3.13 -B "$E/compile202.py" |diff - "$E/rust.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
