#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/quotient184.py" "$@" |diff - "$E/first.log"
python3.13 -B "$E/tiny184.py" |diff - "$E/second.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
