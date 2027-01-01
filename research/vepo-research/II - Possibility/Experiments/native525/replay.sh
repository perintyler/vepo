#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/legal_index.py" |diff - "$E/main.log"
python3.13 -B "$E/tiny525.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
