#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/classes199.py" |diff - "$E/first.log"
python3.13 -B "$E/tiny199.py" |diff - "$E/tiny.log"
python3.13 -B "$E/mean199.py" |diff - "$E/second.log"
python3.13 -B "$E/check199.py" "$@" |diff - "$E/third.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
