#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/verify239.py" |diff - "$E/fixed.log"
python3.13 -B "$E/identity239.py" |diff - "$E/identity.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
