#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/arity571.py" |diff - "$E/main.log"
python3.13 -B "$E/tiny571.py" |diff - "$E/tiny.log"
python3.13 -B "$E/tie571.py" |diff - "$E/tie.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
