#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny479.py" | diff - "$E/tiny.log"
python3.13 -B "$E/price479.py" "$@" |diff - "$E/checked.log"
python3.13 -B "$E/confirm479.py" "$@"|diff - "$E/confirm.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
shasum -a 256 -c dependencies
