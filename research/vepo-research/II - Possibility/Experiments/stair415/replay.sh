#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/grid415.py" "$@" | diff - "$E/main.log"
python3.13 -B "$E/merge415.py" "$@" | diff - "$E/merge.log"
python3.13 -B "$E/tiny415.py" | diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
