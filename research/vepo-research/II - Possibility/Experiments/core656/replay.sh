#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/trace656.py" |diff - "$E/main.log"
python3.13 -B "$E/domains656.py" |diff - "$E/domains.log"
python3.13 -B "$E/control656.py" |diff - "$E/compare.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
