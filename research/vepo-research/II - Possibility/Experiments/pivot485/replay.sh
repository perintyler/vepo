#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny485.py"  |diff - "$E/tiny.log"
python3.13 -B "$E/fixed485.py" "$@" |diff - "$E/fixed.log"
python3.13 -B "$E/react485.py" "$@" |diff - "$E/react.log"
python3.13 -B "$E/confirm485.py" "$@" |diff - "$E/confirm.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
