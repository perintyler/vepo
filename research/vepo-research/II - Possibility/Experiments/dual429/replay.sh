#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny429.py" | diff - "$E/tiny.log"
python3.13 -B "$E/price429.py" "$@" |diff - "$E/price.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
