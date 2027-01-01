#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/bias551.py" |diff - "$E/main.log"
python3.13 -B "$E/tiny551.py" |diff - "$E/tiny.log"
python3.13 -B "$E/labels551.py" |diff - "$E/labels.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
