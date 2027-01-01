#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny353.py" | diff - "$E/tiny.log"
python3.13 -B "$E/fixed353.py" "$@" |diff - "$E/fixed.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
