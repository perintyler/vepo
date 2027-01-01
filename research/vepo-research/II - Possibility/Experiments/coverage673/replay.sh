#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/coverage673.py" |diff - "$E/coverage.log"
python3.13 -B "$E/bound673.py" |diff - "$E/bound.log"
python3.13 -B "$E/diagram673.py" |diff - "$E/diagram.log"
python3.13 -B "$E/verify673.py" |diff - "$E/verify.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
