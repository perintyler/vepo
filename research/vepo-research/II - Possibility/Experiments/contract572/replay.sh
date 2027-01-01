#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/compare572.py" |diff - "$E/compare.log"
python3.13 -B "$E/both572.py" |diff - "$E/both.log"
python3.13 -B "$E/tiny572.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
