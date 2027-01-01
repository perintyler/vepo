#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/splice689.py" |diff - "$E/main.log"
python3.13 -B "$E/iterate689.py" |diff - "$E/iterate.log"
python3.13 -B "$E/double689.py" |diff - "$E/double.log"
python3.13 -B "$E/bridge689.py" |diff - "$E/bridge.log"
python3.13 -B "$E/all689.py" |diff - "$E/all.log"
python3.13 -B "$E/tiny689.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
