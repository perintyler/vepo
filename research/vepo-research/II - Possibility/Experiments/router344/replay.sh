#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny344.py" |diff - "$E/tiny.log"
python3.13 -B "$E/real344.py" "$@" |diff - "$E/main.log"
python3.13 -B "$E/stats344.py" |diff - "$E/stats.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
