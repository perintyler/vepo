#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/integer735.py" |diff - "$E/scope.log"
python3.13 -B "$E/tiny735.py" |diff - "$E/tiny.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
