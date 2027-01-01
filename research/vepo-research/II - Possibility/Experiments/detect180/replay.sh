#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/detect180.py" "$@" |diff - "$E/first.log"
python3.13 -B "$E/tiny180.py" |diff - "$E/second.log"
python3.13 -B "$E/diagram180.py" "$@" |diff - "$E/third.log"
python3.13 -B "$E/tinydiagram180.py" |diff - "$E/fourth.log"
python3.13 -B "$E/compare180.py" |diff - "$E/fifth.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
