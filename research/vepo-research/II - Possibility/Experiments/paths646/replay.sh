#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/paths646.py" "$@" |diff - "$E/main.log"
python3.13 -B "$E/fix646.py" "$@" |diff - "$E/fix.log"
cd "$E"
shasum -a 256 -c EVIDENCE.sha256
