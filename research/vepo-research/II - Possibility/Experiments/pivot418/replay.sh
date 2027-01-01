#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/pin418.py" "$@" | diff - "$E/main.log"
python3.13 -B "$E/pass418.py" "$@" | diff - "$E/pass.log"
python3.13 -B "$E/tiny418.py" | diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
