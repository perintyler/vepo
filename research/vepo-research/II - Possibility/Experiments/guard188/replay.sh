#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/guard188.py" |diff - "$E/first.log"
python3.13 -B "$E/names188.py" "$@" |diff - "$E/second.log"
python3.13 -B "$E/tiny188.py" |diff - "$E/third.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
