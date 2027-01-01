#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test800.py" |diff - "$E/tiny.log"
python3.13 -B "$E/scope800.py" |diff - "$E/scope.log"
python3.13 -B "$E/sum800.py" |diff - "$E/sum.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
