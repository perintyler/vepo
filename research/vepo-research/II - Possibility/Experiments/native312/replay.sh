#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/native312.py" "$1" |diff - "$E/main.log"
python3.13 -B "$E/payload312.py" "$1" |diff - "$E/payload.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
