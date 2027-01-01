#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/logic221.py" |diff - "$E/first.log"
python3.13 -B "$E/project221.py" |diff - "$E/second.log"
python3.13 -B "$E/route221.py" |diff - "$E/final.log"
python3.13 -B "$E/tiny221.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
