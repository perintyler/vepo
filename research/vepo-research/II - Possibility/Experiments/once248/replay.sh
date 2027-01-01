#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/ring248.py" | diff - "$E/ring.log"
python3.13 -B "$E/tiny248.py" | diff - "$E/tiny.log"
python3.13 -B "$E/once248.py" "$@" |diff - "$E/main.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
