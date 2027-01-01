#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/length411.py" "$@" | diff - "$E/length.log"
python3.13 -B "$E/resolve411.py" "$@" | diff - "$E/resolve.log"
python3.13 -B "$E/tiny411.py" | diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
