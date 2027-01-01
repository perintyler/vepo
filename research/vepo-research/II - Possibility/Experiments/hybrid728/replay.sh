#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/hybrid728.py" |diff - "$E/scope.log"
python3.13 -B "$E/truth728.py" |diff - "$E/truth.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
