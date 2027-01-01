#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/diag214.py" |diff - "$E/diag.log"
python3.13 -B "$E/meet214.py" |diff - "$E/run.log"
python3.13 -B "$E/fixed214.py" |diff - "$E/fix.log"
python3.13 -B "$E/tests214.py" |diff - "$E/test.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
