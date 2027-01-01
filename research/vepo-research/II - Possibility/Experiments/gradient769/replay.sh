#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/check769.py" |diff - "$E/check.log"
python3.13 -B "$E/gradient769.py" |diff - "$E/scope.log"
python3.13 -B "$E/compare769.py" |diff - "$E/compare.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
