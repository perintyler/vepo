#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/requests658.py" |diff - "$E/main.log"
python3.13 -B "$E/certificate658.py" |diff - "$E/cert.log"
python3.13 -B "$E/sufficient658.py" |diff - "$E/cover.log"
python3.13 -B "$E/extended658.py" |diff - "$E/extended.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
