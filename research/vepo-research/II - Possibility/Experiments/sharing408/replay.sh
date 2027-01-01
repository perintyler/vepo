#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/pools408.py" "$@" |diff - "$E/main.log"
python3.13 -B "$E/hints408.py" "$@" |diff - "$E/hints.log"
python3.13 -B "$E/global408.py" "$@" |diff - "$E/global.log"
python3.13 -B "$E/tiny408.py" "$@" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
