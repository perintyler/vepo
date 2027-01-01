#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/upper191.py" |diff - "$E/first.log"
python3.13 -B "$E/joint191.py" "$@" |diff - "$E/second.log"
python3.13 -B "$E/tiny191.py" |diff - "$E/third.log"
python3.13 -B "$E/interior191.py" |diff - "$E/fourth.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
