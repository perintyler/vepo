#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/local744.py" |diff - "$E/scope.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
