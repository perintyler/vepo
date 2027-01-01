#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
if [ "$#" -gt 0 ]; then
    python3.13 -B "$E/source668.py" "$@" |diff - "$E/input.log"
    python3.13 -B "$E/audit668.py" "$@" |diff - "$E/audit.log"
fi
python3.13 -B "$E/prepare668.py" |diff - "$E/prepare.log"
python3.13 -B "$E/tiny668.py" |diff - "$E/tiny.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
