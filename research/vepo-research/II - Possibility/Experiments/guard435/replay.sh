#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny435.py" | diff - "$E/tiny.log"
python3.13 -B "$E/limit435.py" "$@" |diff - "$E/limit.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
