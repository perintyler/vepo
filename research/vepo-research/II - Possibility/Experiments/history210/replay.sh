#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/trial210.py" "$@" |diff - "$E/pass.log"
python3.13 -B "$E/tiny210.py" |diff - "$E/tiny.log"
python3.13 -B "$E/summary210.py" |diff - "$E/table.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
