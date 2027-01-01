#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny193.py" |diff - "$E/tiny.log"
python3.13 -B "$E/tinyagain193.py" |diff - "$E/again.log"
python3.13 -B "$E/second193.py" "$@" |diff - "$E/second.log"
python3.13 -B "$E/gains193.py" |diff - "$E/gains.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
