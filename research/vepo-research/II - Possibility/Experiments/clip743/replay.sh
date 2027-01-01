#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/truth743.py" |diff - "$E/truth.log"
python3.13 -B "$E/clip743.py" |diff - "$E/scope.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
