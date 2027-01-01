#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny494.py"  |diff - "$E/tiny.log"
python3.13 -B "$E/persist494.py" "$@" |diff - "$E/main.log"
python3.13 -B "$E/test494.py"  |diff - "$E/test.log"
python3.13 -B "$E/memo494.py" "$@" |diff - "$E/memo.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
