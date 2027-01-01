#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/signal657.py" |diff - "$E/main.log"
python3.13 -B "$E/donor657.py" |diff - "$E/donor.log"
python3.13 -B "$E/native657.py" "$@" |diff - "$E/native.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
