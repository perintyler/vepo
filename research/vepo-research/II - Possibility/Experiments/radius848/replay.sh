#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test848.py" |diff - "$E/test.log"
python3.13 -B "$E/safe848.py" |diff - "$E/safe.log"
python3.13 -B "$E/redo848.py" |diff - "$E/redo.log"
python3.13 -B "$E/gap848.py" |diff - "$E/gap.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
