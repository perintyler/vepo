#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/price419.py" "$@"|diff - "$E/main.log"
python3.13 -B "$E/undo419.py" "$@"|diff - "$E/undo.log"
python3.13 -B "$E/tiny419.py"|diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
