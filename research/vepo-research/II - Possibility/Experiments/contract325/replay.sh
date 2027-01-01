#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny325.py" |diff - "$E/tiny.log"
python3.13 -B "$E/continue325.py" |diff - "$E/continued.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
