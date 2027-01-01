#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/lines831.py" |diff - "$E/lines.log"
python3.13 -B "$E/test831.py" |diff - "$E/test.log"
python3.13 -B "$E/sharp831.py" |diff - "$E/sharp.log"
python3.13 -B "$E/panel831.py" |diff - "$E/main.log"
python3.13 -B "$E/brief831.py" |diff - "$E/brief.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
