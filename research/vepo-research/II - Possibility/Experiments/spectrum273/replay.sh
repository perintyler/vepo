#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/check273.py" |diff - "$E/check.log"
python3.13 -B "$E/fixed273.py" "$@" |diff - "$E/fixed.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
