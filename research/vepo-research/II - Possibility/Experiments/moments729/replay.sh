#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/moments729.py" |diff - "$E/scope.log"
python3.13 -B "$E/truth729.py" |diff - "$E/truth.log"
python3.13 -B "$E/split729.py" |diff - "$E/split.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
