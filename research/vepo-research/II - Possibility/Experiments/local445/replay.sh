#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny445.py" | diff - "$E/tiny.log"
python3.13 -B "$E/validate445.py" | diff - "$E/validate.log"
python3.13 -B "$E/local445.py" "$@" | diff - "$E/main.log"
python3.13 -B "$E/propagate445.py" "$@" | diff - "$E/prop.log"
python3.13 -B "$E/resolve445.py" "$@" | diff - "$E/solve.log"
python3.13 -B "$E/all445.py" "$@" | diff - "$E/all.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
