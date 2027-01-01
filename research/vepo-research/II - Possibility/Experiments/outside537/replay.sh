#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/cache537.py" |diff - "$E/data.log"
python3.13 -B "$E/tiny537.py" |diff - "$E/tiny.log"
python3.13 -B "$E/direct537.py" |diff - "$E/direct.log"
python3.13 -B "$E/total537.py" |diff - "$E/total.log"
python3.13 -B "$E/report537.py" |diff - "$E/report.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
