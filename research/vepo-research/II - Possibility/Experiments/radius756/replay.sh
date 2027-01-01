#!/bin/bash
set -euo pipefail
E="$(cd "$(dirname "$0")" && pwd)"
source "$E/env"
python3.13 -B "$E/test756.py" |diff - "$E/oracle.log"
python3.13 -B "$E/paired756.py" |diff - "$E/pair.log"
python3.13 -B "$E/fixed756.py" |diff - "$E/scope.log"
cd "$E";shasum -a 256 -c EVIDENCE.sha256
