#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/tiny749.py" |diff - "$E/tiny.log"
python3.13 -B "$E/credit749.py" |diff - "$E/scope.log"
python3.13 -B "$E/verify749.py" |diff - "$E/verify.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
